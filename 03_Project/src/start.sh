#!/bin/bash
# Start the whole bell on the Pi:  bash start.sh        (stage 3, over MQTT with TLS)
#                                  bash start.sh 1      (stage 1, plain MQTT)
#                                  bash start.sh 3 --flip   (camera upside down)
#                                  bash start.sh stop
#                                  bash start.sh lock | unlock   (ignore new pushes, e.g. during the demo)
#                                  bash start.sh password 1234   (panel password, works at once)
# If ~/.bell/repo.git exists, a new push to main is copied here and the server restarts by itself.
# doorbell/ is never copied: the box holds its own calibration.
# Runs the broker, the USB gateway, the server and the HTTPS tunnel. Ctrl+C stops all four.
# Closing the Remote shell window does not stop it. Starting again replaces the running copy.
# Fixed address: put URL=https://... and TUNNEL_TOKEN=... in ~/.bell/tunnel.conf. Without it, a random one is used.
set -eo pipefail
cd "$(dirname "$0")"
STAGE="${1:-3}"; shift || true
ARGS=("$@")
BELL="$HOME/.bell"; LOGS="$BELL/logs"; PY=.venv/bin/python; REPO="$BELL/repo.git"
mkdir -p "$LOGS"
case "$STAGE" in
  lock) touch "$BELL/lock"; echo "New pushes are ignored until: bash start.sh unlock"; exit 0;;
  password) [ -n "${1:-}" ] || { echo "Use: bash start.sh password 1234"; exit 1; }
    exec $PY lab.py --stage 3 --password "$1";;
  unlock) rm -f "$BELL/lock"; echo "New pushes are used again"; exit 0;;
esac
if OLD="$(cat "$BELL/start.pid" 2>/dev/null)" && [ "$OLD" != $$ ] && grep -qs start.sh "/proc/$OLD/cmdline"; then
  kill "$OLD"; for _ in $(seq 20); do [ -d "/proc/$OLD" ] || break; sleep .5; done
fi
[ "$STAGE" != stop ] || exit 0
echo $$ >"$BELL/start.pid"
trap '' HUP
# Succeeds only when a new version was copied in. Files are replaced, not overwritten, so this running script is safe.
pull(){
  [ -d "$REPO" ] && [ ! -e "$BELL/lock" ] || return 1
  timeout 25 git -C "$REPO" fetch -q --depth 1 origin main 2>"$LOGS/update.log" || return 1
  local new; new="$(git -C "$REPO" rev-parse FETCH_HEAD)" || return 1
  [ "$new" != "$(cat "$BELL/deployed" 2>/dev/null)" ] || return 1
  local tmp="$BELL/new" f changed=1
  rm -rf "$tmp"; mkdir "$tmp"
  git -C "$REPO" archive "$new" 03_Project/src 2>>"$LOGS/update.log" | tar -x --strip-components=2 -C "$tmp" || return 1
  if ! { bash -n "$tmp/start.sh" && $PY -m py_compile "$tmp"/*.py; } 2>>"$LOGS/update.log"; then
    echo "New push ${new:0:7} has a syntax error, keeping the old version. See $LOGS/update.log"
    echo "$new" >"$BELL/deployed"; return 1
  fi
  cmp -s "$tmp/requirements.txt" requirements.txt || $PY -m pip install -q -r "$tmp/requirements.txt" || return 1
  for f in "$tmp"/*; do
    [ -f "$f" ] || continue
    cmp -s "$f" "${f##*/}" || { cp --remove-destination "$f" . || return 1; changed=0; }
  done
  echo "$new" >"$BELL/deployed"
  [ $changed != 0 ] || echo "Updated to ${new:0:7}"
  return $changed
}
if pull; then exec bash start.sh "$STAGE" "${ARGS[@]}"; fi
[ -d "$BELL" ] && [ -f "$BELL/tls.conf" ] || $PY prepare.py
PORT="$(ls /dev/ttyACM* /dev/ttyUSB* 2>/dev/null | head -n 1 || true)"
[ -n "$PORT" ] || { echo "UNO not found. Check its USB cable."; exit 1; }
command -v cloudflared >/dev/null || {
  echo "Installing cloudflared (once)"
  curl -fL -o /tmp/cloudflared.deb "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-$(dpkg --print-architecture).deb"
  sudo apt-get install -y /tmp/cloudflared.deb
}
PIDS=()
finish(){ trap - EXIT INT TERM; kill ${KIOSK:-} ${NAP:-} "${PIDS[@]}" 2>/dev/null || true; wait 2>/dev/null || true; echo "stopped"; }
trap finish EXIT; trap "finish; exit 0" INT TERM
run(){ local name="$1"; shift; "$@" >"$LOGS/$name.log" 2>&1 & PIDS+=("$!"); }

# Phones join again after every start, so an old key is never needed.
$PY lab.py --stage "$STAGE" --reset-key
CONF=tls; [ "$STAGE" -ge 2 ] || CONF=plain
run broker mosquitto -c "$BELL/$CONF.conf" -v
sleep 1
run gateway env PYTHONUNBUFFERED=1 $PY gateway.py "$PORT" --stage "$STAGE"
run server env PYTHONUNBUFFERED=1 $PY lab.py --stage "$STAGE" --camera "$@"
URL="" TUNNEL_TOKEN=""
# Asks a public DNS, so a "not found" answer is not remembered by the Pi.
answers(){ curl -fs -m 5 --doh-url https://1.1.1.1/dns-query -o /dev/null "$URL/resident" || curl -fs -m 5 -o /dev/null "$URL/resident"; }
if [ -n "${KEEP_PID:-}" ] && kill -0 "$KEEP_PID" 2>/dev/null; then
  PIDS+=("$KEEP_PID"); URL="$KEEP_URL"   # same tunnel after an update, so the address stays
elif [ -f "$BELL/tunnel.conf" ]; then
  . "$BELL/tunnel.conf"; URL="${URL%/}"
  run tunnel env TUNNEL_TOKEN="$TUNNEL_TOKEN" cloudflared tunnel run
else
  run tunnel cloudflared tunnel --url http://127.0.0.1:8080
  for _ in $(seq 40); do
    URL="$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' "$LOGS/tunnel.log" | grep -v '//api\.' | head -n 1 || true)"
    [ -n "$URL" ] && break; sleep 1
  done
fi
unset KEEP_PID KEEP_URL
OPEN=""
if [ -n "$URL" ]; then
  echo "Waiting for $URL to open (up to 1 minute). Do not scan before the QR appears."
  for _ in $(seq 30); do if answers; then OPEN=1; break; fi; sleep 2; done
fi
for i in 0 1 2; do kill -0 "${PIDS[$i]}" 2>/dev/null || { echo "Something stopped. Last lines:"; tail -n 5 "$LOGS"/{broker,gateway,server}.log; exit 1; }; done
# Open the door screen without typing a password (the box has no keyboard). Safe to fail: log in by hand instead.
SCREEN="http://127.0.0.1:8080/display#i=$($PY -c 'import json,os;print(json.load(open(os.path.expanduser("~/.bell/links.json")))["B01"])')"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
export WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-$(cd "$XDG_RUNTIME_DIR" 2>/dev/null && ls -d wayland-? 2>/dev/null | head -n 1)}"
VIEW=""
if [ -n "$WAYLAND_DISPLAY" ]; then VIEW=wayland
elif [ -S /tmp/.X11-unix/X0 ]; then VIEW=x11; export DISPLAY=:0 XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}"; fi
BROWSER="$(command -v chromium || command -v chromium-browser || true)"
if [ -n "$BROWSER" ] && [ -n "$VIEW" ]; then
  pkill -f "user-data-dir=$BELL/screen" 2>/dev/null && sleep 1 || true
  rm -f "$BELL"/screen/Singleton*
  "$BROWSER" --ozone-platform=$VIEW --user-data-dir="$BELL/screen" --no-first-run --kiosk --noerrdialogs --password-store=basic "$SCREEN" >"$LOGS/screen.log" 2>&1 &
  KIOSK=$!; sleep 4
  if kill -0 "$KIOSK" 2>/dev/null; then echo "Box screen: opened on the Pi"
  else echo "Box screen: the browser closed. Last lines:"; tail -n 5 "$LOGS/screen.log"; echo "Open by hand on the Pi: $SCREEN"; fi
elif [ -z "$BROWSER" ]; then echo "Box screen: no browser. Run: sudo apt-get install -y chromium"
else
  echo "Box screen: the Pi is not showing its desktop, so nothing can open on it. Run once:"
  echo "  sudo raspi-config nonint do_boot_behaviour B4 && sudo reboot"
fi
echo
if [ -n "$URL" ] && [ -z "$OPEN" ]; then
  echo "PHONES CANNOT OPEN $URL yet, so no QR is shown. Last lines of the tunnel:"; tail -n 5 "$LOGS/tunnel.log"
  if [ -f "$BELL/tunnel.conf" ]; then echo "Check URL in ~/.bell/tunnel.conf, and the public hostname (HTTP, localhost:8080) in Cloudflare."
  else echo "Change to another phone hotspot and run start.sh again."; fi
elif [ -n "$URL" ]; then $PY lab.py --stage "$STAGE" --links "$URL"; else echo "No tunnel. See $LOGS/tunnel.log"; fi
echo "Password login if needed:   $URL/resident  $URL/courier     cat ~/.bell/codes.json"
echo "Ctrl+C stops everything. Closing this window does not."
[ ! -d "$REPO" ] || echo "Following pushes to main.   Before the demo: bash ~/src/start.sh lock"
alive(){ local p; for p in "${PIDS[@]}"; do kill -0 "$p" 2>/dev/null || return 1; done; }
N=0
while alive; do
  sleep 3 & NAP=$!; wait "$NAP" || true
  N=$((N+1)); [ $((N%10)) = 0 ] || continue
  if pull; then
    echo "Restarting with the new version. Phones join again, the address stays."
    trap '' INT TERM; trap - EXIT
    if [ -n "$OPEN" ]; then export KEEP_PID="${PIDS[3]}" KEEP_URL="$URL"; unset 'PIDS[3]'; fi
    kill ${KIOSK:-} "${PIDS[@]}" 2>/dev/null || true
    for p in "${PIDS[@]}"; do wait "$p" 2>/dev/null || true; done
    trap - INT TERM
    exec bash start.sh "$STAGE" "${ARGS[@]}"
  fi
done
echo "A part stopped. Last lines:"; tail -n 5 "$LOGS"/*.log
