#!/usr/bin/env bash
# Run the REAL Gazebo Jetty GUI in a private browser-accessible virtual display.
set -eo pipefail
cd "$(dirname "$0")"
mode="${1:-avoid}"
case "$mode" in avoid|plan|ai) ;; *) echo "Usage: bash run_gazebo_gui.sh avoid|plan|ai" >&2; exit 2;; esac
source /opt/ros/lyrical/setup.bash

for cmd in gz ros2 Xvfb xdpyinfo openbox x11vnc websockify python3; do
  command -v "$cmd" >/dev/null || { echo "Missing $cmd. Install packages from GAZEBO_GUI.md." >&2; exit 1; }
done
test -f /usr/share/novnc/vnc.html || { echo "noVNC assets missing. See GAZEBO_GUI.md."; exit 1; }
ros2 pkg prefix ros_gz_bridge >/dev/null || { echo "Install ros-lyrical-ros-gz first." >&2; exit 1; }

# Never forward the raw VNC port. Web access is limited to loopback and authenticated
# by the private Codespaces forwarded port plus a temporary VNC password.
runtime="$(mktemp -d)"
chmod 700 "$runtime"
pids=()
cleanup() {
  for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done
  wait 2>/dev/null || true
  rm -f "$runtime/vnc.pass"
  echo "Session stopped. Temporary logs: $runtime"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

export DISPLAY=:97
export LIBGL_ALWAYS_SOFTWARE=1
export QT_X11_NO_MITSHM=1
export XDG_RUNTIME_DIR="$runtime"
# Isolate the Gazebo Transport topics from any other Gazebo session.
export GZ_PARTITION="portfolio-gui-$$"
if xdpyinfo -display "$DISPLAY" >/dev/null 2>&1; then
  echo "Display $DISPLAY already in use. Stop your previous Gazebo GUI first." >&2
  exit 1
fi
Xvfb "$DISPLAY" -screen 0 1440x900x24 +extension GLX -nolisten tcp >"$runtime/xvfb.log" 2>&1 &
pids+=("$!")
for i in {1..50}; do
  if xdpyinfo -display "$DISPLAY" >/dev/null 2>&1; then break; fi
  sleep 0.2
done
if ! xdpyinfo -display "$DISPLAY" >/dev/null 2>&1; then
  cat "$runtime/xvfb.log"; exit 1
fi
openbox >"$runtime/openbox.log" 2>&1 &
pids+=("$!")

vnc_password="$(python3 -c 'import secrets,string; print("".join(secrets.choice(string.ascii_letters+string.digits) for _ in range(8)))')"
x11vnc -storepasswd "$vnc_password" "$runtime/vnc.pass" >/dev/null
x11vnc -display "$DISPLAY" -localhost -rfbport 5901 -rfbauth "$runtime/vnc.pass" -forever -shared >"$runtime/vnc.log" 2>&1 &
pids+=("$!")
websockify --web=/usr/share/novnc 127.0.0.1:6080 127.0.0.1:5901 >"$runtime/websockify.log" 2>&1 &
pids+=("$!")

# Start Gazebo WITH GUI. It uses Xvfb virtual display, not a custom 3D webpage.
gz sim -r gazebo/lab.sdf >"$runtime/gazebo.log" 2>&1 &
pids+=("$!")
ros2 run ros_gz_bridge parameter_bridge \
  '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan' \
  '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry' \
  '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist' >"$runtime/bridge.log" 2>&1 &
pids+=("$!")
if [[ "$mode" == ai ]]; then
  python3 gazebo_ai_demo.py >"$runtime/controller.log" 2>&1 &
else
  python3 gazebo_demo.py "$mode" >"$runtime/controller.log" 2>&1 &
fi
pids+=("$!")

echo ""
echo "Gazebo Jetty GUI: open PRIVATE port 6080 in Codespaces, then /vnc.html."
echo "Click Connect and enter this temporary VNC password: $vnc_password"
echo "Optional pink telemetry page: PRIVATE port 8000."
echo "Mode: $mode | logs: $runtime"
echo "Allow time for software rendering to start. Ctrl+C stops everything."
unset vnc_password
# Watch processes and show diagnostic logs if one stops.
set +e
wait -n
status=$?
echo "A Gazebo GUI session process stopped (status $status). Recent logs:"
for f in xvfb openbox vnc websockify gazebo bridge controller; do
  echo "--- $f ---"; tail -n 15 "$runtime/$f.log" 2>/dev/null || true
done
exit "$status"
