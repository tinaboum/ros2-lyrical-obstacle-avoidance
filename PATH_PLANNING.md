# A* path planning in ROS 2 Lyrical

Second, independent demonstration in the same repository. It uses a known static map, A* on an 8-connected grid, collision-checked path simplification and a waypoint-tracking controller.

## Run
Stop the original demo with Ctrl+C, then in the Codespaces terminal:
```bash
git pull
source /opt/ros/lyrical/setup.bash
python3 path_demo.py
```
Open private port 8000 from the Ports tab. Dashed yellow = planned path; green = actual trajectory.

## Inspect real ROS communication
In another terminal:
```bash
source /opt/ros/lyrical/setup.bash
ros2 node list
ros2 topic list
ros2 topic echo /plan --qos-durability transient_local --once
ros2 topic echo /odom --once
```

- `astar_planner` computes waypoints and publishes `/plan` (nav_msgs/Path) with transient-local durability.
- `simulated_robot` publishes `/odom` (nav_msgs/Odometry) and accepts `/cmd_vel`.
- `path_follower` subscribes to both and publishes `/cmd_vel` (geometry_msgs/Twist).
- A* prioritizes the lowest f = g + h; g is cost from start, h is straight-line distance to goal. Obstacles are inflated by robot radius + a safety margin.
- The robot stops when it is within 0.10 m of the final waypoint. This is a static-map learning project; no SLAM, dynamic re-planning, Nav2, Gazebo, or physical robot is used.
- Local algorithm tests: `python3 test_path_planning.py`. The actual ROS 2 runtime must be tested in the Codespace.
