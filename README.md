# ROS 2 Lyrical | Robotics Projects

This repository brings together three small robotics projects I worked on to explore autonomous navigation and robot control with ROS 2. Each project can run with a lightweight 2D simulation in the browser or with an optional Gazebo simulation.

The Gazebo version uses a 3D robot and simulated LiDAR in Gazebo Jetty. The browser version is simpler and doesn't require Gazebo.

## Getting started

I use **GitHub Codespaces** with a ROS 2 Lyrical container, so the commands below run in the Codespaces terminal rather than directly in Windows.

Open **Code → Codespaces → Create codespace on main**, then run:

```bash
source /opt/ros/lyrical/setup.bash
echo "$ROS_DISTRO"
```

For a Gazebo run, install the extra dependencies once:

```bash
bash setup_gazebo.sh
```

In Codespaces, keep forwarded ports **Private**. Run one project at a time and stop it with **Ctrl+C** before starting another.

## 1. Obstacle avoidance

A mobile robot moves through a small environment using simulated LiDAR measurements. Its ROS 2 controller reads `/scan`, checks for obstacles ahead, and publishes velocity commands to `/cmd_vel` to keep moving or turn toward the clearer direction.

**Run without Gazebo (2D browser simulation)**

```bash
source /opt/ros/lyrical/setup.bash
python3 demo.py
```

Open **port 8000** from the Codespaces **Ports** tab to see the robot move.

**Run with Gazebo (3D GUI)**

```bash
bash run_gazebo_gui.sh avoid
```

Open private **port 6080**, go to `/vnc.html`, click Connect, and enter the temporary password shown in the terminal. Port 8000 provides the optional telemetry dashboard.

**Run Gazebo without the GUI (headless)**

```bash
bash run_gazebo.sh avoid
```

Open private port 8000 for the dashboard.

[Code and explanation](study/01-obstacle-avoidance.md)

## 2. A* path planning

This project uses the A* algorithm to find a route between a starting point and a goal on a known map. The planner avoids mapped obstacles, and a separate ROS 2 node follows the waypoints using odometry and velocity commands. This is static-map planning, not SLAM or dynamic replanning.

**Run without Gazebo (2D browser simulation)**

```bash
source /opt/ros/lyrical/setup.bash
python3 path_demo.py
```

Open private port 8000 to see the planned path and robot trajectory.

**Run with Gazebo (3D GUI)**

```bash
bash run_gazebo_gui.sh plan
```

Open private port 6080 at `/vnc.html`, using the temporary password from the terminal. Port 8000 shows the path dashboard.

**Run Gazebo without the GUI (headless)**

```bash
bash run_gazebo.sh plan
```

Open private port 8000 for the dashboard.

[Code and explanation](study/02-path-planning.md)

## 3. Embodied AI — learned robot behavior

For this project, I used a simple imitation-learning approach. A decision tree is trained on examples from a rule-based controller, then predicts whether the robot should move forward, turn left or turn right based on simulated LiDAR readings. The robot's actions change what it senses next.

**Run without Gazebo (2D browser simulation)**

```bash
source /opt/ros/lyrical/setup.bash
python3 ai_demo.py
```

Open private port 8000 to see the robot and its predicted actions.

**Run with Gazebo (3D GUI)**

```bash
bash run_gazebo_gui.sh ai
```

Open private port 6080 at `/vnc.html`, using the temporary password from the terminal. Port 8000 shows the AI dashboard.

The learned policy is trained with the lightweight simulator; using it in Gazebo is an additional simulation experiment, not a separately trained Gazebo model.

[Code and explanation](study/03-embodied-ai.md)

## Notes

- ROS 2 nodes exchange `LaserScan`, `Twist`, `Odometry` and `Path` messages, depending on the project.
- The lightweight simulations use Python and a browser dashboard. The optional Gazebo versions use Gazebo Jetty, an SDF world, and `ros_gz_bridge`.
- The Gazebo setup and GUI launchers are provided, but still need to be checked in the target Codespace before being considered validated runs.

For more setup details, see [Gazebo GUI setup](GAZEBO_GUI.md) or [headless Gazebo setup](GAZEBO.md).
