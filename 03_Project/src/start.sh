#!/bin/bash
# Start the whole bell on the Pi:  bash start.sh        (stage 3, over MQTT with TLS)
#                                  bash start.sh 1      (stage 1, plain MQTT)
#                                  bash start.sh 3 --flip   (camera upside down)
#                                  bash start.sh stop
# Runs the broker, the USB gateway, the server and the HTTPS tunnel. Ctrl+C stops all four.
# Closing the Remote shell window does not stop it. Starting again replaces the running copy.
# Fixed address: put URL=https://... and TUNNEL_TOKEN=... in ~/.bell/tunnel.conf. Without it, a random one is used.
set -eo pipefail
cd "$(dirname "$0")"
STAGE="${1:-3}"; shift || true
BELL="$HOME/.bell"; LOGS="$BELL/logs"; PY=.venv/bin/python
mkdir -p "$LOGS"
if OLD="$(cat "$BELL/start.pid" 2>/dev/null)" && grep -qs start.sh "/proc/$OLD/cmdline"; then
  kill "$OLD"; for _ in $(seq 20); do [ -d "/proc/$OLD" ] || break; sleep .5; done
fi
[ "$STAGE" != stop ] || exit 0
echo $$ >"$BELL/start.pid"
trap '' HUP
[ -d "$BELL" ] && [ -f "$BELL/tls.conf" ] || $PY prepare.py
PORT="$(ls /dev/ttyACM* /dev/ttyUSB* 2>/dev/null | head -n 1 || true)"
[ -n "$PORT" ] || { echo "UNO not found. Check its USB cable."; exit 1; }
command -v cloudflared >/dev/null || {
  echo "Installing cloudflared (once)"
  curl -fL -o /tmp/cloudflared.deb "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-$(dpkg --print-architecture).deb"
  sudo apt-get install -y /tmp/cloudflared.deb
}
PIDS=()
finish(){ trap - EXIT INT TERM; kill ${KIOSK:-} "${PIDS[@]}" 2>/dev/null || true; wait 2>/dev/null || true; echo "stopped"; }
trap finish EXIT INT TERM
run(){ local name="$1"; shift; "$@" >"$LOGS/$name.log" 2>&1 & PIDS+=("$!"); }

# Phones join again after every start, so an old key is never needed.
$PY lab.py --stage "$STAGE" --reset-key
CONF=tls; [ "$STAGE" -ge 2 ] || CONF=plain
run broker mosquitto -c "$BELL/$CONF.conf" -v
sleep 1
run gateway env PYTHONUNBUFFERED=1 $PY gateway.py "$PORT" --stage "$STAGE"
run server env PYTHONUNBUFFERED=1 $PY lab.py --stage "$STAGE" --camera "$@"
URL="" TUNNEL_TOKEN=""
if [ -f "$BELL/tunnel.conf" ]; then
  . "$BELL/tunnel.conf"; URL="${URL%/}"
  run tunnel env TUNNEL_TOKEN="$TUNNEL_TOKEN" cloudflared tunnel run
  for _ in $(seq 30); do curl -fs -m 5 -o /dev/null "$URL/resident" && break; sleep 1; done
  curl -fs -m 5 -o /dev/null "$URL/resident" || echo "WARNING: $URL does not answer yet. See $LOGS/tunnel.log and the hostname settings in Cloudflare."
else
  run tunnel cloudflared tunnel --url http://127.0.0.1:8080
  for _ in $(seq 40); do
    URL="$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' "$LOGS/tunnel.log" | head -n 1 || true)"
    [ -n "$URL" ] && break; sleep 1
  done
fi
for i in 0 1 2; do kill -0 "${PIDS[$i]}" 2>/dev/null || { echo "Something stopped. Last lines:"; tail -n 5 "$LOGS"/{broker,gateway,server}.log; exit 1; }; done
# Open the door screen without typing a password (the box has no keyboard). Safe to fail: log in by hand instead.
SCREEN="http://127.0.0.1:8080/display#i=$($PY -c 'import json,os;print(json.load(open(os.path.expanduser("~/.bell/links.json")))["B01"])')"
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
export WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-$(cd "$XDG_RUNTIME_DIR" 2>/dev/null && ls -d wayland-? 2>/dev/null | head -n 1)}"
BROWSER="$(command -v chromium || command -v chromium-browser || true)"
if [ -n "$BROWSER" ] && [ -n "$WAYLAND_DISPLAY" ]; then
  "$BROWSER" --ozone-platform=wayland --kiosk --noerrdialogs --password-store=basic "$SCREEN" >"$LOGS/screen.log" 2>&1 &
  KIOSK=$!
else echo "Open on the box screen: $SCREEN"; fi
echo
if [ -n "$URL" ]; then $PY lab.py --stage "$STAGE" --links "$URL"; else echo "No tunnel. See $LOGS/tunnel.log"; fi
[ "$STAGE" -lt 3 ] || echo "Projector for the attack:   $URL/join?board"
echo "Password login if needed:   $URL/resident  $URL/courier     cat ~/.bell/codes.json"
echo "Ctrl+C stops everything. Closing this window does not."
wait -n "${PIDS[@]}" || true
echo "A part stopped. Last lines:"; tail -n 5 "$LOGS"/*.log
