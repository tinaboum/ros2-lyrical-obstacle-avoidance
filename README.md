# ROS 2 Lyrical – Autonomous obstacle avoidance

**Actual Gazebo 3-D desktop in Codespaces:** [GUI execution guide (all three projects)](GAZEBO_GUI.md).

## Study and execute — beginner guides

Each guide has copyable execution commands, ROS topic/node diagrams, a beginner vocabulary, and expandable line-by-line source explanations.

- [Project 1 — Obstacle avoidance](study/01-obstacle-avoidance.md)
- [Project 2 — A* path planning](study/02-path-planning.md)
- [Project 3 — Embodied AI: learned robot behavior](study/03-embodied-ai.md)


A small original educational demo. Two genuine ROS 2 Python nodes exchange LaserScan and Twist messages. A lightweight custom 2-D simulator generates distances, integrates velocity and visualizes the robot in the browser. No Gazebo, AI or physical hardware is used.

## Start in GitHub Codespaces (Windows browser, no local Ubuntu)
1. Open this repository on GitHub. The devcontainer configuration is already included. Keep the repository and forwarded port private while testing.
2. In the repository, select Code > Codespaces > Create codespace on main. Wait for the official preinstalled ROS 2 Lyrical container to load.
3. In the Codespaces terminal:
   ```bash
   source /opt/ros/lyrical/setup.bash
   echo "$ROS_DISTRO"
   python3 demo.py
   ```
4. Open the Ports tab, locate port 8000, and open it in the browser. Keep port visibility Private. The demo runs automatically.
5. Open another terminal (source Lyrical there too) and inspect the ROS graph:
   ```bash
   source /opt/ros/lyrical/setup.bash
   ros2 node list
   ros2 topic list
   ros2 topic echo /scan --once
   ros2 topic echo /cmd_vel --once
   ```
6. Stop with Ctrl+C and stop the codespace after use. Personal accounts include a limited monthly Codespaces allowance. Check your usage/spending limit.

## Other cloud ROS 2 environments
If an environment already has genuine ROS 2 Lyrical, rclpy, sensor_msgs, and geometry_msgs, upload model.py, demo.py and dashboard.html and run the same command. A browser-accessible port 8000 must be available.

## Explain it
- simulated_robot publishes /scan (sensor_msgs/msg/LaserScan) and subscribes to /cmd_vel (geometry_msgs/msg/Twist).
- obstacle_avoidance subscribes to /scan and publishes /cmd_vel.
- When the nearest front reading is below 0.72 m, stop forward motion; turn toward the freer side. Continue turning until 0.90 m clearance, then move forward.
- The world is a small software model: movement uses a differential-drive approximation, and distance measurements use geometric ray intersections.
- The code is a learning example, not a certified safety system or production navigation stack.

## Verification
The geometry and controller logic can be tested without ROS using python3 test_model.py.
The ROS 2 / Codespaces integration must be executed in a real Lyrical environment before claiming a completed ROS 2 demonstration.
