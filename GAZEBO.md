# Optional Gazebo Jetty backend (ROS 2 Lyrical)

**Want Gazebo's actual 3-D GUI in Codespaces?** See [GAZEBO_GUI.md](GAZEBO_GUI.md) for the browser desktop launcher (all three projects).

Both existing lightweight demos remain unchanged in how they run. This is an optional real Gazebo physics and sensor simulator, not the default.

## Setup (in Codespaces, not your Windows laptop)

Stop the lightweight demo using Ctrl+C, then:
```bash
git pull
source /opt/ros/lyrical/setup.bash
sudo apt-get update
sudo apt-get install -y ros-lyrical-ros-gz
```
If your terminal runs as root, omit sudo. Installation may take time and use disk space and Codespaces quota. Keep port 8000 private.

## Start one project
```bash
bash run_gazebo.sh avoid
```
Or, for A* path planning:
```bash
bash run_gazebo.sh plan
```
Open port 8000 in the Ports tab. Stop with Ctrl+C before switching. The browser dashboard plots the simulated robot, scan and path; Gazebo is running headlessly (no desktop GUI). On a Linux desktop with Gazebo installed, `gz sim -g` can open its 3-D GUI while the simulation is running.

## Architecture
- One SDF world: 8 × 5 m lab, physical walls and three cylinders, pink differential-drive robot, GPU LiDAR, two driven wheels and passive support.
- Gazebo DiffDrive consumes velocity commands. OdometryPublisher provides simulator ground-truth pose in the known map frame, not estimated encoder odometry.
- ros_gz_bridge transports /scan (LaserScan), /odom (Odometry), and /cmd_vel (Twist) between Gazebo and ROS 2.
- Avoidance uses the same reactive algorithm as the lightweight demo.
- A* uses the same fixed, inflated map and follows waypoints, not SLAM, Nav2 or dynamic obstacle avoidance.

## Verify in a second terminal
```bash
source /opt/ros/lyrical/setup.bash
echo "$ROS_DISTRO"
ros2 topic list
ros2 topic echo /scan --once --qos-reliability best_effort
ros2 topic echo /odom --once
ros2 topic echo /cmd_vel --once
```

The Gazebo backend needs acceptance testing in a real Lyrical/Gazebo runtime. If the headless OGRE2 renderer does not provide scans on your Codespace, stop it and use the original `python3 demo.py` or `python3 path_demo.py` for the interview rather than claiming Gazebo worked. The existing scripts do not require Gazebo.

Official setup: https://gazebosim.org/docs/jetty/ros_installation/
