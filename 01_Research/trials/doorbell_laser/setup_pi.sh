#!/bin/bash
# Runs on the Pi, from the boot partition:  bash /boot/firmware/bell/setup_pi.sh
# Copies src to ~/src, installs what it needs, runs check.py and compiles the UNO sketch.
# Safe to run again after a network failure. Does not upload to the UNO.
set -eo pipefail
[ "$(id -u)" -ne 0 ] || { echo "Run without sudo"; exit 1; }
HERE="$(cd "$(dirname "$0")" && pwd)"
BIN="$HOME/.local/bin"
LOG="$HOME/setup_arduino.log"
step(){ echo; echo "=== $*"; }
trap 'echo; echo "FAILED at line $LINENO. Send a screenshot of the lines above."' ERR

step "1/6 copy src"
if [ -e "$HOME/src" ]; then echo "~/src exists, kept as is"; else cp -r "$HERE/src" "$HOME/src"; fi
mkdir -p "$BIN"

step "2/6 Arduino tools (background, log: $LOG)"
(
  set -e
  [ -x "$BIN/arduino-cli" ] || curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh | BINDIR="$BIN" sh
  "$BIN/arduino-cli" core update-index
  "$BIN/arduino-cli" core install arduino:avr
  "$BIN/arduino-cli" lib install Servo
  "$BIN/arduino-cli" compile -b arduino:avr:uno "$HOME/src/doorbell"
) >"$LOG" 2>&1 &
ARD=$!

step "3/6 system packages"
sudo apt-get update
sudo apt-get install -y python3-venv python3-picamera2 mosquitto mosquitto-clients fonts-noto-cjk
# The bell starts its own broker on the same port.
sudo systemctl disable --now mosquitto
sudo usermod -aG dialout "$USER"

step "4/6 Python packages"
cd "$HOME/src"
[ -d .venv ] || python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install -r requirements.txt

step "5/6 prepare and check"
.venv/bin/python prepare.py
.venv/bin/python check.py

step "6/6 wait for Arduino tools"
if wait "$ARD"; then tail -n 3 "$LOG"; else tail -n 15 "$LOG"; echo "Arduino part FAILED, run this script again"; exit 1; fi
grep -qs '.local/bin' "$HOME/.bashrc" || echo 'export PATH="$PATH:$HOME/.local/bin"' >> "$HOME/.bashrc"

echo; echo "ALL DONE"
