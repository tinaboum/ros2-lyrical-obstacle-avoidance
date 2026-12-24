# ROS 2 – Robotics projects

Three projects using Python and ROS 2 Lyrical: obstacle avoidance, A* path planning and imitation learning. I've included a simple 2D simulation and a Gazebo Jetty version for each.

## Setup

Open the repository in GitHub Codespaces (Code > Codespaces).

```bash
source /opt/ros/lyrical/setup.bash
```

For Gazebo, run this once:

```bash
bash setup_gazebo.sh
```

For the 2D simulations, open port 8000 from the Ports tab.

For the Gazebo GUI, open port 6080, add `/vnc.html` to the URL and connect using the password printed in the terminal. The 2D dashboard is also available on port 8000.

Keep both ports private. Use Ctrl+C to stop a simulation before running another one.

## 1. Obstacle avoidance

The robot moves forward until it detects an obstacle with its LiDAR. It then turns towards the side with more space before continuing.

Without Gazebo:

```bash
source /opt/ros/lyrical/setup.bash
python3 demo.py
```

With Gazebo:

```bash
bash run_gazebo_gui.sh avoid
```

Gazebo (headless):

```bash
bash run_gazebo.sh avoid
```

[Project details](study/01-obstacle-avoidance.md)

## 2. A* path planning

Here the goal is to get the robot from point A to point B. A* calculates a path on a known map, and the robot follows it using odometry. The dashboard shows both the planned path and the actual trajectory.

Without Gazebo:

```bash
source /opt/ros/lyrical/setup.bash
python3 path_demo.py
```

With Gazebo:

```bash
bash run_gazebo_gui.sh plan
```

Gazebo (headless):

```bash
bash run_gazebo.sh plan
```

[Project details](study/02-path-planning.md)

## 3. Embodied AI / imitation learning

Instead of directly programming the robot's decisions, this version trains a decision tree using examples from a rule-based controller. The model uses LiDAR readings to decide whether to move forward, turn left or turn right.

Without Gazebo:

```bash
source /opt/ros/lyrical/setup.bash
python3 ai_demo.py
```

With Gazebo:

```bash
bash run_gazebo_gui.sh ai
```

[Project details](study/03-embodied-ai.md)

---

Gazebo setup: [GUI](GAZEBO_GUI.md) / [Headless](GAZEBO.md)

Gazebo execution still needs to be tested in Codespaces. The AI model is trained on data from the 2D simulator.
