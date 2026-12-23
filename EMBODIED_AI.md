# Embodied AI mini-project — learned robot behavior

A simple introduction to physical/embodied AI concepts using **behavioral cloning**, a form of imitation learning. The robot observes simulated LiDAR, chooses an action using a trained decision tree, and moves. Its next scan depends on its movement.

## Run in the existing ROS 2 Lyrical Codespace

Stop any other demo first (Ctrl+C).

```bash
git pull
source /opt/ros/lyrical/setup.bash
python3 ai_demo.py
```

Open private port 8000. There are no additional dependencies, AI subscriptions, physical hardware, or Gazebo requirements for this demo.

## How it works

1. Collect 1,400 simulated LiDAR examples at random collision-free poses; a simple programmed expert labels each example Forward, Turn left, or Turn right, with simulated previous-action memory.
2. Train a decision tree to imitate those labels, discovering split thresholds from data.
3. Measure agreement on 350 separately generated scans from the same lab.
4. At runtime, the ROS 2 learned_policy node subscribes to /scan, extracts features, predicts an action and publishes Twist on /cmd_vel. The expert is **not** called for runtime decisions.
5. The simulator moves the agent and generates a new scan, closing the perception-action loop.

```text
Training: simulated LiDAR → expert labels → decision tree
Runtime:  /scan → learned_policy → /cmd_vel → simulated_robot → /scan
```

## Verify without ROS

```bash
python3 learned_policy.py
python3 -m unittest -v test_learned_policy
```

The agreement score measures imitation of the rule-based teacher, not generalization to a new building or real-world safety. This simple example is not a vision-language-action model, reinforcement learning, or an industrial physical AI system. It uses the existing lightweight 2-D simulator.
