#!/usr/bin/env bash
# One-time Gazebo Jetty + graphical browser access setup in the Lyrical Codespace.
set -eo pipefail
cd "$(dirname "$0")"
if [[ ! -f /opt/ros/lyrical/setup.bash ]]; then
  echo "This installer must be run within the ROS 2 Lyrical Codespace." >&2
  exit 1
fi
source /opt/ros/lyrical/setup.bash
if [[ "${ROS_DISTRO:-}" != lyrical ]]; then
  echo "Expected ROS 2 Lyrical, found ${ROS_DISTRO:-unknown}." >&2
  exit 1
fi
if [[ "$EUID" -eq 0 ]]; then
  elevate=()
else
  command -v sudo >/dev/null || { echo "Administrator permissions are required." >&2; exit 1; }
  elevate=(sudo)
fi
echo "Installing Gazebo and the private browser desktop dependencies in this Linux container..."
"${elevate[@]}" apt-get update
"${elevate[@]}" apt-get install -y ros-lyrical-ros-gz xvfb x11-utils openbox x11vnc novnc websockify libgl1-mesa-dri

echo "Checking installed tools..."
source /opt/ros/lyrical/setup.bash
ros2 pkg prefix ros_gz_bridge
gz sim --versions
for cmd in Xvfb xdpyinfo openbox x11vnc websockify; do command -v "$cmd"; done
test -f /usr/share/novnc/vnc.html
echo "Installation checks passed. Launch: bash run_gazebo_gui.sh avoid"
echo "Or select plan or ai. Keep browser ports 6080 and 8000 private."
