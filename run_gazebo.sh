#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")"
mode="${1:-avoid}"
if [[ "$mode" != avoid && "$mode" != plan ]]; then
  echo "Usage: bash run_gazebo.sh avoid|plan" >&2
  exit 2
fi
source /opt/ros/lyrical/setup.bash
command -v gz >/dev/null || { echo "Install ros-lyrical-ros-gz first (see GAZEBO.md)."; exit 1; }
pids=()
cleanup() {
  for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done
  wait 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
export LIBGL_ALWAYS_SOFTWARE=1
gz sim -s -r --headless-rendering gazebo/lab.sdf &
pids+=("$!")
ros2 run ros_gz_bridge parameter_bridge \
  '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan' \
  '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry' \
  '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist' &
pids+=("$!")
python3 gazebo_demo.py "$mode" &
pids+=("$!")
wait -n
