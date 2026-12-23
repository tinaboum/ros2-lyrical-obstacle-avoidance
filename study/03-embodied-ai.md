# Project 3 — ROS 2 learned robot behavior (Embodied AI introduction)

> **Quick start:** Run this after opening the existing ROS 2 Lyrical Codespace. All commands, key concepts and line-by-line source explanations for this project are in this one guide. You do not need to install Ubuntu on your Windows laptop.

## 1. Execute — copy the whole block

If another project is running, click its terminal and press **Ctrl+C** first. Open the terminal in the repository folder (Codespaces normally starts there).

```bash
git pull
source /opt/ros/lyrical/setup.bash
echo "$ROS_DISTRO"
python3 ai_demo.py
```

When the server is running, click **Ports → 8000 → Open in Browser**. Keep its visibility private. To stop the program, press **Ctrl+C**. One demo at a time: they all use port 8000 and some of the same topics.

### Every execution word

| Command or word | Easy explanation |
|---|---|
| `git` | Version-control program; GitHub stores the remote repository. |
| `pull` | Fetch and integrate the latest repository commits into this Codespace. If Git reports conflicting local edits, stop and resolve them instead of overwriting your work. |
| `source` | Execute a shell setup file in the current terminal, so its environment changes remain available. |
| `/opt` | Linux directory commonly used for installed optional software. |
| `/opt/ros/lyrical` | Installation location of ROS 2 Lyrical inside the Linux container. |
| `setup.bash` | Shell setup script that exposes ROS executables, modules and libraries to this terminal. |
| `echo` | Print text to the terminal. |
| `$` | Expand an environment variable. |
| `ROS_DISTRO` | Variable containing the ROS distribution name; expected result is `lyrical`. |
| `"..." ` | Quotes keep the expanded value together as one argument. |
| `python3` | Launch the Python 3 interpreter in the remote Linux environment. |
| `ai_demo.py` | The entry-point script. Python automatically imports its helper files and starts the project. |
| `Ctrl+C` | Interrupt the running program; its shutdown code cleans up resources. |
| Port 8000 | The web dashboard's HTTP port, forwarded to your browser; not the ROS topic transport. |

## 2. What are we building?

A decision tree learns actions from 1,400 expert-labelled examples of simulated LiDAR measurements. During driving, the model — not the expert rules — predicts forward, left or right. This is behavioral cloning, a simple form of imitation learning.

```text
TRAINING: simulated LiDAR + expert labels --> trained decision tree
RUNTIME: simulated_robot -- /scan (LaserScan) --> learned_policy
learned_policy -- /cmd_vel (Twist) --> simulated_robot
```

| Node | Subscribes | Publishes |
|---|---|---|
| `simulated_robot` | `/cmd_vel` (Twist) | `/scan` (LaserScan) |
| `learned_policy` | `/scan` (LaserScan) | `/cmd_vel` (Twist) |

Topics are named communication channels. Publishers send typed messages; subscribers receive them. Two or three nodes can run in the same Python process because `rclpy` and the executor give them separate ROS identities. The dashboard is an HTTP handler — not an extra ROS node.

### Why the laptop does not need Ubuntu

```text
Windows browser → Codespaces remote VS Code → Linux container → ROS 2 + Python
                                                                       ↓
                                                         private port 8000 → browser
```

- **GitHub** stores these source files.
- **Codespaces** provides a remote Linux development environment.
- **Container image** `ros:lyrical-ros-base` supplies Linux userspace, ROS 2 and the base development tools.
- **.devcontainer/devcontainer.json** tells Codespaces which image to use and what port to forward.
- **ROS 2** provides nodes/topics and communication; **Python** contains our algorithm.
- **HTML/CSS/JavaScript** draw the visualization using simulator state requested from the Python HTTP server at `/state`.

We use Linux remotely, not natively on Windows. GitHub itself is not acting as the robot simulator.

## 3. Inspect the ROS system

Keep the first terminal running the project. Open a **second** terminal and run these commands one by one:

```bash
source /opt/ros/lyrical/setup.bash
ros2 node list
ros2 topic list
ros2 topic info /scan
ros2 topic echo /scan --once
ros2 topic echo /cmd_vel --once
ros2 topic hz /scan
```

| Word | What it does |
|---|---|
| `ros2` | ROS 2 command-line application. |
| `node list` | List active ROS nodes. |
| `topic list` | List discovered topics. |
| `topic info /scan` | Report type and publisher/subscriber counts for LiDAR topic. |
| `topic echo` | Print messages sent on a topic. |
| `--once` | Stop after one message. |
| `/scan` | Topic containing LiDAR distances. |
| `/cmd_vel` | Topic containing forward and rotational speed commands. |
| `/odom` | Robot position/orientation and velocity message (path project or optional Gazebo). |
| `/plan` | Navigation Path containing waypoints (path project only). |
| `--qos-durability transient_local` | Request retained plan (path project): the planner publishes once. |
| `topic hz /scan` | Measure the incoming LiDAR message rate; Ctrl+C stops measuring. |

## 4. Read the code, starting with the important part

Start with `features()`, `train_policy()` and `Tree.predict()` in `learned_policy.py`; then `LearnedController.on_scan()` in `ai_demo.py`. The training happens once before ROS starts. No LLM, VLA, deep neural network, API, physical robot or extra installation is used. Agreement on the 350 held-out scans from the same map is only agreement with the teacher, not safety or generalization.

### Python + ROS vocabulary (keep this nearby)

| Word / symbol | Meaning |
|---|---|
| `import` | Load a module or library. |
| `from ... import ...` | Load a specific class/function from a module. |
| `class` | Define a blueprint for objects. `class A(Node)` is a ROS node subclass. |
| `def` / `return` | Define a function / send its result back to the caller. |
| `self` | The current object, such as the current node. |
| `__init__` / `super()` | Constructor / access the parent class implementation. |
| `=` / `==` / `!=` | Assign a value / compare equality / compare inequality. |
| `if`, `elif`, `else` | Conditional branching. |
| `for`, `while`, `continue`, `break` | Repeat over items; repeat while condition true; skip this iteration; leave loop. |
| `and`, `or`, `not` | Boolean AND, OR, NOT. |
| `[]`, `()`, `{}` | List / tuple (or function call) / dictionary (or set). Brackets also access an item or slice. |
| `len()`, `min()`, `max()`, `sum()` | Number of items, smallest, largest, total. |
| `:` and indentation | Open an indented code block (or express a slice/typing in other contexts). |
| `#` / triple quotes | Comment / documentation string. |
| `msg` / `callback` | Received message / function called when event happens. |
| `with lock:` | Protect shared data from simultaneous HTTP and ROS accesses. |
| `try`, `except`, `finally` | Run code, catch an error/interrupt, always clean up. |
| `v`, `w`, `theta`, `dt` | Linear velocity, angular velocity, heading angle, elapsed time step. |
| `rclpy` | ROS 2 Python client library. |
| `create_publisher(Type, topic, 10)` | Send standard message Type on topic, keeping history depth 10 (not 10 Hz). |
| `create_subscription(Type, topic, callback, 10)` | Receive messages on topic and call callback, with depth 10. |
| `create_timer(0.1, callback)` | Schedule callback every 0.1 seconds (nominally 10 Hz). |
| `executor.spin()` | Run the event loop so timers and subscriptions are processed. |
| `LaserScan` / `Twist` / `Odometry` / `Path` | Standard ROS messages for range scans, velocity, pose/velocity estimate, and planned waypoints. |
| `x,y` / `linear.x` / `angular.z` | Planar position / forward speed / yaw rotation speed. |
| `header.stamp` / `frame_id` | ROS timestamp / reference-frame label. A label is not a TF transform. |
| HTTP / JSON / HTML / CSS / JS | Browser transport / data text format / page structure / visual style / drawing and updates. |


## 5. Exact code: line-by-line reference

Expand a file below when revising. These are the original lines with explanations; do not paste the tables into your terminal. All nonblank lines are covered, including repeated helper code used by this project.

<details>
<summary><strong>ai_demo.py — 66 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `"""Embodied-AI-inspired ROS 2 demo: learned LiDAR-to-action policy."""` | Explains that the ROS 2 controller uses a learned policy. |
| 2 | `from http.server import ThreadingHTTPServer` | HTTP server to display the browser page. |
| 3 | `from pathlib import Path` | Locate the HTML file. |
| 4 | `from threading import Thread` | Background thread for web server. |
| 5 | `import rclpy` | ROS Python library. |
| 6 | `from rclpy.node import Node` | ROS node base class. |
| 7 | `from rclpy.executors import SingleThreadedExecutor` | Callback executor. |
| 8 | `from sensor_msgs.msg import LaserScan` | Standard LiDAR message. |
| 9 | `from geometry_msgs.msg import Twist` | Standard velocity command message. |
| 10 | `from demo import Simulator, Dashboard, state, lock` | Reuse simulator and dashboard infrastructure plus shared state and lock. |
| 11 | `from learned_policy import features, train_policy, ACTIONS` | Import feature extractor, training routine and action-to-velocity lookup. |
| 13 | `class LearnedController(Node):` | Define a learned controller node. |
| 14 | `def __init__(self, tree):` | Constructor takes the trained tree. |
| 15 | `super().__init__("learned_policy")` | Initialize ROS node with name learned_policy. |
| 16 | `self.tree = tree` | Save trained model. |
| 17 | `self.previous = 0` | Start previous action memory at zero. |
| 18 | `self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)` | Publish Twist commands to /cmd_vel; depth 10. |
| 19 | `self.create_subscription(LaserScan, "/scan", self.on_scan, 10)` | Subscribe to LaserScan on /scan and call on_scan; depth 10. |
| 21 | `def on_scan(self, msg):` | Define callback run whenever a scan arrives. |
| 22 | `if len(msg.ranges) != 61:` | Check that scan contains expected 61 rays. |
| 23 | `return` | Ignore unexpected lengths (the simulator's command timeout stops if no new command). |
| 24 | `x = features(msg.ranges, self.previous)` | Extract the three numeric features from scan and previous decision. |
| 25 | `self.previous = self.tree.predict(x)` | Predict an action using the model and save the label as memory. |
| 26 | `v, w, action = ACTIONS[self.previous]` | Translate the action label into forward speed, yaw speed and action name. |
| 27 | `cmd = Twist()` | Create Twist command. |
| 28 | `cmd.linear.x, cmd.angular.z = v, w` | Fill its linear and angular velocity fields. |
| 29 | `self.cmd_pub.publish(cmd)` | Publish to the robot. |
| 30 | `with lock:` | Lock shared dashboard data. |
| 31 | `state.update(front=x[0], v=v, w=w, mode=action)` | Store front range, velocities and predicted action. |
| 33 | `class AIDashboard(Dashboard):` | Extend the common dashboard handler. |
| 34 | `def do_GET(self):` | Handle GET requests from browser. |
| 35 | `if self.path != "/":` | If not request for main page... |
| 36 | `return super().do_GET()` | Use parent implementation for /state and other paths. |
| 37 | `data = Path(__file__).with_name("ai_dashboard.html").read_bytes()` | Open the AI visualization HTML file. |
| 38 | `self.send_response(200)` | Send HTTP success status. |
| 39 | `self.send_header("Content-Type", "text/html; charset=utf-8")` | Declare UTF-8 HTML. |
| 40 | `self.send_header("Cache-Control", "no-store")` | Avoid cached pages. |
| 41 | `self.end_headers()` | Finish headers. |
| 42 | `self.wfile.write(data)` | Send HTML bytes. |
| 44 | `def main():` | Main application function. |
| 45 | `tree, accuracy, n_train, n_test = train_policy()` | Train the tree and evaluate before starting ROS nodes. |
| 46 | `print(f"Trained on {n_train} demonstrations. Expert agreement on {n_test} separate scans: {accuracy:.1%}")` | Print training count and held-out teacher agreement. |
| 47 | `rclpy.init()` | Initialize ROS 2. |
| 48 | `with lock:` | Acquire lock. |
| 49 | `state.update(accuracy=accuracy, n_train=n_train, n_test=n_test)` | Save training metrics to dashboard. |
| 50 | `sim, controller = Simulator(), LearnedController(tree)` | Create the virtual robot and learned controller, passing in the trained model. |
| 51 | `executor = SingleThreadedExecutor()` | Create executor. |
| 52 | `executor.add_node(sim)` | Register simulated robot. |
| 53 | `executor.add_node(controller)` | Register learned controller. |
| 54 | `server = ThreadingHTTPServer(("0.0.0.0", 8000), AIDashboard)` | Create web server on port 8000. |
| 55 | `Thread(target=server.serve_forever, daemon=True).start()` | Begin serving on a background thread. |
| 56 | `print("Open private port 8000 for the learned policy demo.", flush=True)` | Print instructions. |
| 57 | `try:` | Begin protected run. |
| 58 | `executor.spin()` | Process ROS callbacks until interrupted. |
| 59 | `except KeyboardInterrupt:` | Handle Ctrl+C. |
| 60 | `pass` | Nothing further in exception handler. |
| 61 | `finally:` | Always execute cleanup. |
| 62 | `server.shutdown()` | Stop web server. |
| 63 | `server.server_close()` | Close network socket. |
| 64 | `executor.shutdown()` | Stop ROS executor. |
| 65 | `sim.destroy_node()` | Destroy simulator node. |
| 66 | `controller.destroy_node()` | Destroy learned model node. |
| 67 | `if rclpy.ok():` | Check if ROS context remains active. |
| 68 | `rclpy.shutdown()` | Shut it down. |
| 70 | `if __name__ == "__main__":` | Guard: only run main when file is launched directly. |
| 71 | `main()` | Call main. |

</details>

<details>
<summary><strong>learned_policy.py — 76 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `"""A tiny learned LiDAR policy, trained through behavioral cloning (no extra packages)."""` | Describes the learned LiDAR policy: simple behavioral cloning. |
| 2 | `from dataclasses import dataclass` | dataclass creates a class constructor and field handling automatically. |
| 3 | `import math` | Math functions for distance and heading. |
| 4 | `import random` | random generates reproducible artificial training samples. |
| 5 | `from model import WIDTH, HEIGHT, RADIUS, OBSTACLES, decide, scan_distances, step_pose` | Import virtual map, expert rule, scan and motion helper (step_pose is imported but not used in this file). |
| 7 | `ACTIONS = {0: (0.4, 0.0, "Forward"), 1: (0.0, 1.1, "Turn left"), -1: (0.0, -1.1, "Turn right")}` | Map action labels 0, +1, −1 to v, w and human-readable names. |
| 9 | `def features(ranges, previous_turn):` | Define feature extraction from scan and previous action. |
| 10 | `# Perception: reduce 61 LiDAR rays into two informative features and memory.` | Comment: reduce raw scan to two numeric quantities plus memory. |
| 11 | `front = min(ranges[22:39])` | Front feature: shortest distance in the central rays. |
| 12 | `gap = (sum(ranges[40:]) - sum(ranges[:21])) / 21` | Left-minus-right average clearance difference, using two groups of 21 rays. |
| 13 | `return (front, gap, previous_turn)` | Return the three features (front clearance, side gap, previous turn). |
| 15 | `@dataclass` | Decorator auto-generates the Tree constructor. |
| 16 | `class Tree:` | Define one tree node; leaves store an action and branches split features. |
| 17 | `action: int` | Integer action label. |
| 18 | `feature: int = -1` | Feature index; −1 indicates a leaf. |
| 19 | `threshold: float = 0.0` | Numeric threshold a split will compare against. |
| 20 | `left: object = None` | Left child, initially empty. |
| 21 | `right: object = None` | Right child, initially empty. |
| 23 | `def predict(self, x):` | Function to predict an action from input features x. |
| 24 | `if self.feature == -1:` | If this is a leaf node... |
| 25 | `return self.action` | Return its action. |
| 26 | `return (self.left if x[self.feature] <= self.threshold else self.right).predict(x)` | Otherwise choose left for value ≤ threshold, right otherwise, and recursively predict. |
| 28 | `def train_tree(rows, depth=5):` | Define tree training on labeled rows; depth 5 limits complexity. |
| 29 | `"""Learn feature thresholds by minimizing class impurity on demonstrations."""` | Documentation: find thresholds that reduce class impurity. |
| 30 | `labels = (-1, 0, 1)` | Three possible action classes. |
| 31 | `counts = {a: sum(y == a for _, y in rows) for a in labels}` | Count how many training examples have each label; _ ignores feature vector here. |
| 32 | `node = Tree(max(labels, key=counts.get))` | Create node with majority label (max chooses label with highest count). |
| 33 | `if depth == 0 or len(rows) < 8 or counts[node.action] == len(rows):` | Stop splitting when depth is exhausted, too few rows remain, or all labels agree. |
| 34 | `return node` | Return the leaf. |
| 35 | `def impurity(count, size):` | Define a function to measure how mixed the labels are. |
| 36 | `return size - sum(n*n for n in count.values()) / size if size else 0.0` | Weighted Gini impurity: zero for all-same labels, higher for a mix; avoid division by zero. |
| 37 | `best = (impurity(counts, len(rows)), None, None)` | Start with no split and parent impurity as the best score. |
| 38 | `for feature in range(3):` | Try each of the three features. |
| 39 | `ordered = sorted(rows, key=lambda row: row[0][feature])` | Sort training examples by the selected feature; lambda is a small anonymous function. |
| 40 | `left = dict.fromkeys(labels, 0)` | Create left-side class counts, starting at zero. |
| 41 | `right = counts.copy()` | Copy all original counts into right-side counts. |
| 42 | `for i, (x, y) in enumerate(ordered[:-1]):` | Walk through sorted rows except last; i is index, x features, y label. |
| 43 | `left[y] += 1` | Move current sample's label count to the left group. |
| 44 | `right[y] -= 1` | Remove it from the right group. |
| 45 | `nxt = ordered[i+1][0][feature]` | Read next sample's value for the feature. |
| 46 | `if x[feature] == nxt or i < 2 or len(rows)-i-1 < 3:` | Skip equal values or splits with fewer than three rows on either side. |
| 47 | `continue` | Continue to the next candidate threshold. |
| 48 | `score = impurity(left, i+1) + impurity(right, len(rows)-i-1)` | Add weighted impurity of the left and right groups. |
| 49 | `if score < best[0] - 1e-9:` | If score is lower (with numerical tolerance), this split is better. |
| 50 | `best = (score, feature, (x[feature]+nxt)/2)` | Save score, feature index, and midpoint threshold. |
| 51 | `_, feature, threshold = best` | Extract the best feature and threshold; ignore measurement score. |
| 52 | `if feature is None:` | If none improved impurity... |
| 53 | `return node` | Keep this node as a leaf. |
| 54 | `node.feature, node.threshold = feature, threshold` | Store the learned split details. |
| 55 | `node.left = train_tree([r for r in rows if r[0][feature] <= threshold], depth-1)` | Recursively train on examples whose feature is at or below threshold, one less depth. |
| 56 | `node.right = train_tree([r for r in rows if r[0][feature] > threshold], depth-1)` | Recursively train on examples whose feature exceeds threshold. |
| 57 | `return node` | Return the completed tree node. |
| 59 | `def demonstrations(n, seed):` | Define demonstration generation; n is requested sample count and seed controls randomness. |
| 60 | `"""Collect labeled scans at random collision-free poses in the simulated lab."""` | Documentation: simulated scans and expert labels from collision-free starting poses. |
| 61 | `rng = random.Random(seed)` | Make reproducible random generator. |
| 62 | `rows = []` | Initialize dataset. |
| 63 | `while len(rows) < n:` | Continue until n examples are collected. |
| 64 | `x = rng.uniform(RADIUS, WIDTH-RADIUS)` | Sample x centre within wall clearance. |
| 65 | `y = rng.uniform(RADIUS, HEIGHT-RADIUS)` | Sample y centre within wall clearance. |
| 66 | `if any(math.hypot(x-ox, y-oy) <= r+RADIUS for ox,oy,r in OBSTACLES):` | Check whether position overlaps any obstacle. |
| 67 | `continue` | Skip invalid positions. |
| 68 | `theta = rng.uniform(-math.pi, math.pi)` | Sample random heading from −π to +π. |
| 69 | `scan = scan_distances(x,y,theta)` | Generate simulated LiDAR scan here. |
| 70 | `previous = rng.choice((-1,0,1))` | Sample previous turn memory among right/straight/left. |
| 71 | `_, _, action, _ = decide(scan, previous)` | Ask the programmed expert for its action label; ignore speed and front-distance outputs. |
| 72 | `rows.append((features(scan, previous), action))` | Add (features, expert action) to training examples. |
| 73 | `return rows` | Return dataset. |
| 75 | `def train_policy():` | Define the complete training and evaluation function. |
| 76 | `training = demonstrations(1400, 24)` | Generate 1,400 training examples with fixed seed 24. |
| 77 | `testing = demonstrations(350, 25)` | Generate 350 separate test examples with seed 25 in the same simulated map. |
| 78 | `tree = train_tree(training)` | Train decision tree on training rows only. |
| 79 | `accuracy = sum(tree.predict(x)==y for x,y in testing)/len(testing)` | Evaluate fraction of test predictions that equal the expert action. |
| 80 | `return tree, accuracy, len(training), len(testing)` | Return learned tree, agreement, and both dataset sizes. |
| 82 | `if __name__ == "__main__":` | Run following lines only when executed directly. |
| 83 | `tree, accuracy, n_train, n_test = train_policy()` | Train and evaluate. |
| 84 | `print(f"Training scans: {n_train}; held-out scans: {n_test}; agreement with expert: {accuracy:.1%}")` | Print the counts and formatted percentage, not real robot safety or generalization. |

</details>

<details>
<summary><strong>ai_dashboard.html — 30 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `<!doctype html>` | Declare HTML5 document format. |
| 2 | `<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ROS 2 Learned Robot Policy</title>` | Start HTML in English; head sets UTF-8 encoding, responsive mobile viewport, and browser tab title. |
| 3 | `<style>` | Start CSS styles. |
| 4 | `*{box-sizing:border-box}body{margin:0;background:#fcfafb;color:#1f1b20;font:15px Inter,system-ui,sans-serif}main{max-width:970px;margin:auto;padding:32px}h1{letter-spacing:-.035em;font-size:clamp(22px,4vw,35px);margin:0 0 5px}p{color:#6f646a;margin:8px 0 22px}.board{box-shadow:0 8px 24px #1f1b2008;background:#ffffff;border:1px solid #e8dce1;border-radius:14px;padding:10px}canvas{display:block;width:100%;height:auto;border-radius:8px}.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin-top:14px}.stat{background:#ffffff;border:1px solid #e8dce1;border-radius:10px;padding:12px}small{display:block;color:#6f646a;margin-bottom:5px}strong{font-size:20px;color:#1f1b20}.flow{font:13px monospace;color:#8d4158;padding:15px 0;overflow-wrap:anywhere}.offline{color:#a3384c}` | CSS defines appearance, not ROS behavior. * sets border-box sizing; body sets blush/off-white background and charcoal font; main limits width; h1 and p style text; .board styles the simulation card; canvas scales the drawing; .stats uses responsive CSS grid; .stat, small, strong and .flow style metrics/labels; .offline colors connection errors. # followed by hex digits is a color. |
| 5 | `</style></head><body><main>` | Close style and head; begin body and main content. |
| 6 | `<div style="font-size:11px;letter-spacing:.13em;font-weight:700;color:#90536a;margin-bottom:8px">TINHINENE.B · EMBEDDED SYSTEMS &amp; ROBOTICS</div><h1>Embodied AI · Learning from demonstrations</h1><p id="status">Connecting to the ROS 2 demo…</p>` | Show portfolio name, project heading and status text. id=status lets JavaScript update the corresponding element. |
| 7 | `<div class="board"><canvas width="800" height="500" id="world"></canvas></div>` | Create a canvas element of 800×500 internal pixels for drawing the virtual world. |
| 8 | `<div class="stats"><div class="stat"><small>Front range</small><strong id="front">—</strong></div><div class="stat"><small>Linear velocity</small><strong id="v">—</strong></div><div class="stat"><small>Angular velocity</small><strong id="w">—</strong></div><div class="stat"><small>Model prediction</small><strong id="mode">—</strong></div></div>` | Build live metric cards with IDs that JavaScript can update. |
| 9 | `<div class="stats"><div class="stat"><small>Training demonstrations</small><strong id="train">—</strong></div><div class="stat"><small>Held-out expert agreement</small><strong id="accuracy">—</strong><small id="test" style="margin-top:6px">Separate scans from the same simulated lab</small></div></div>` | Show training example count and held-out agreement; separate test count. |
| 10 | `<div class="flow" id="flow">LiDAR /scan → learned_policy → /cmd_vel → simulated_robot</div>` | Render the ROS communication flow as text. |
| 11 | `<p id="description">Behavioral cloning: a small decision tree learns actions from expert-labeled LiDAR scans. Simulation only; this is not a foundation model or a guarantee of collision-free driving.</p>` | Describe what the project does and its limitations. |
| 12 | `</main><script>` | Close main section and start JavaScript. |
| 13 | `const c=document.getElementById('world'),ctx=c.getContext('2d'),$=id=>document.getElementById(id);` | const declares constants. c finds canvas by ID, ctx is 2D drawing context and $ is short function to find an element by ID. |
| 14 | `const px=x=>x*100,py=y=>500-y*100;` | Arrow functions convert metres to pixels: x times 100, y inverted because screen y increases downward. |
| 15 | `function render(s){` | Define render(s), called with JSON simulator state. |
| 16 | `ctx.fillStyle='#fcfafb';ctx.fillRect(0,0,800,500);` | Select off-white fill and repaint the full canvas. |
| 17 | `ctx.strokeStyle='#eee3e7';ctx.lineWidth=1;for(let x=0;x<=800;x+=50){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,500);ctx.stroke()}for(let y=0;y<=500;y+=50){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(800,y);ctx.stroke()}` | Select pale grid color; two loops draw vertical and horizontal gridlines every 50 pixels. |
| 18 | `ctx.strokeStyle='#aa939e';ctx.lineWidth=4;ctx.strokeRect(2,2,796,496);` | Set border stroke color/width and draw the room boundary. |
| 19 | `for(const [x,y,r] of s.obstacles){ctx.beginPath();ctx.arc(px(x),py(y),px(r),0,Math.PI*2);ctx.fillStyle='#b8a6af';ctx.fill();ctx.strokeStyle='#88747e';ctx.stroke()}` | For each circular obstacle tuple (x,y,r), open a path, draw circle, fill in muted gray, outline it. |
| 20 | `const [x,y,t]=s.pose;` | Unpack robot's x, y and heading t. |
| 21 | `ctx.lineWidth=1;ctx.strokeStyle='#b2648538';` | Set thin translucent rose strokes for sensor rays. |
| 22 | `for(let i=0;i<s.scan.length;i++){if(i%2)continue;let a=t+s.angles[i],r=s.scan[i];ctx.beginPath();ctx.moveTo(px(x),py(y));ctx.lineTo(px(x+r*Math.cos(a)),py(y+r*Math.sin(a)));ctx.stroke()}` | For each scan distance, draw only alternate rays for clarity. Combine heading and ray angle; use cosine/sine to compute ray endpoint. Draw a line from robot to hit point. |
| 23 | `if(s.trail.length){ctx.beginPath();ctx.moveTo(px(s.trail[0][0]),py(s.trail[0][1]));for(const p of s.trail)ctx.lineTo(px(p[0]),py(p[1]));ctx.strokeStyle='#526f66';ctx.lineWidth=2;ctx.stroke()}` | If trail has points, connect them as a sage-colored line. |
| 24 | `ctx.save();ctx.translate(px(x),py(y));ctx.rotate(-t);ctx.fillStyle='#e7a6b8';ctx.strokeStyle='#985369';ctx.lineWidth=2;ctx.beginPath();ctx.arc(0,0,23,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.fillStyle='#1f1b20';ctx.fillRect(-15,-26,26,7);ctx.fillRect(-15,19,26,7);ctx.fillStyle='#1f1b20';ctx.beginPath();ctx.moveTo(20,0);ctx.lineTo(0,-9);ctx.lineTo(0,9);ctx.closePath();ctx.fill();ctx.restore();` | Save canvas coordinate state; translate origin to robot centre, rotate by negative heading due to screen direction; draw rose circular body, two dark wheel rectangles and a triangular heading indicator; restore canvas state. |
| 25 | `$('status').textContent='ROS 2 '+s.distro+' • Live learned-policy simulation';$('status').className='';` | Update status label with ROS distribution and learned-policy simulation text. |
| 26 | `$('train').textContent=s.n_train.toLocaleString();$('accuracy').textContent=(s.accuracy*100).toFixed(1)+'%';$('test').textContent=s.n_test+' separate scans from the same simulated lab';` | Display training count, percentage of expert agreement on held-out scans, and test size. |
| 27 | `$('front').textContent=s.front===null?'—':s.front.toFixed(2)+' m';$('v').textContent=s.v.toFixed(2)+' m/s';$('w').textContent=s.w.toFixed(2)+' rad/s';$('mode').textContent=s.mode;` | Update front range or remaining distance, linear speed, yaw speed and predicted/controller mode. toFixed formats decimals; ternary condition displays a dash for missing data. |
| 28 | `}` | End render function. |
| 29 | `async function poll(){try{let r=await fetch('/state',{cache:'no-store'});if(!r.ok)throw Error('offline');render(await r.json())}catch(e){$('status').textContent='Connection lost — start ai_demo.py to reconnect';$('status').className='offline'}finally{setTimeout(poll,100)}}poll();` | Define asynchronous polling: fetch /state without cache, check HTTP reply, parse JSON and redraw; on error show connection lost; finally schedule next poll in 100 ms. Call poll once to start. |
| 30 | `</script></body></html>` | Close JavaScript, body and HTML document. |

</details>

<details>
<summary><strong>test_learned_policy.py — 24 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `import math` | Import mathematics. |
| 2 | `import unittest` | Import Python unit test framework. |
| 3 | `from learned_policy import train_policy, features, ACTIONS` | Load training routine, feature function and command lookup. |
| 4 | `from model import scan_distances, step_pose` | Load simulation scan and movement. |
| 6 | `class LearnedPolicyTests(unittest.TestCase):` | Class groups learning tests. |
| 7 | `@classmethod` | Decorator makes method receive test class rather than instance. |
| 8 | `def setUpClass(cls):` | Setup class runs once before tests. |
| 9 | `cls.tree, cls.accuracy, _, _ = train_policy()` | Train once; save tree and held-out agreement, ignore size outputs. |
| 11 | `def test_held_out_expert_agreement(self):` | Define evaluation test. |
| 12 | `self.assertGreaterEqual(self.accuracy, 0.95)` | Check teacher agreement at least 95% on separate same-world test scans. |
| 14 | `def test_simulated_rollout(self):` | Define simulated driving test. |
| 15 | `pose, previous, distance = (1.0,2.5,0.0), 0, 0.0` | Initial pose and previous action; accumulate distance travelled. |
| 16 | `for _ in range(2000):` | Execute 2,000 simulation steps. |
| 17 | `previous = self.tree.predict(features(scan_distances(*pose),previous))` | Extract features from virtual scan and predict action from trained tree. |
| 18 | `v,w,_ = ACTIONS[previous]` | Convert predicted label to velocity commands; ignore action string. |
| 19 | `next_pose = step_pose(pose,v,w,0.1)` | Calculate updated pose. |
| 20 | `delta = math.hypot(next_pose[0]-pose[0],next_pose[1]-pose[1])` | Measure actual position change. |
| 21 | `if v:` | If forward movement was commanded... |
| 22 | `self.assertGreater(delta,0)` | Check translation was nonzero (simulation rejected no forward step in this rollout). |
| 23 | `distance += delta` | Accumulate distance. |
| 24 | `pose = next_pose` | Save the new pose. |
| 25 | `self.assertGreater(distance,30)` | Assert robot moved at least 30 m over the rollout. |
| 27 | `if __name__ == "__main__":` | Check whether file is launched directly. |
| 28 | `unittest.main()` | Run unit tests. |

</details>

<details>
<summary><strong>demo.py — 102 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `"""Start two real ROS 2 nodes and a tiny web visualization."""` | Describes two ROS nodes plus web visualization. |
| 2 | `import json` | JSON converts Python data into a text format usable by the browser. |
| 3 | `import os` | os reads environment variables. |
| 4 | `from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer` | Imports HTTP request handling and a server that can handle requests concurrently. |
| 5 | `from pathlib import Path` | Path helps locate files relative to this Python file. |
| 6 | `from threading import Thread, Lock` | Thread runs the web server alongside ROS; Lock protects shared data. |
| 7 | `from time import monotonic` | monotonic supplies a clock for elapsed time, unaffected by wall-clock adjustments. |
| 8 | `from rclpy.node import Node` | Node is the ROS 2 Python base class. |
| 9 | `from rclpy.executors import SingleThreadedExecutor` | Executor runs callbacks one at a time. |
| 10 | `import rclpy` | rclpy is the Python client library for ROS 2. |
| 11 | `from sensor_msgs.msg import LaserScan` | Imports the standard LiDAR message. |
| 12 | `from geometry_msgs.msg import Twist` | Imports the standard linear/angular velocity message. |
| 13 | `from model import ANGLES, MAX_RANGE, OBSTACLES, WIDTH, HEIGHT, decide, scan_distances, step_pose` | Imports map settings, expert algorithm, synthetic sensor and motion functions. |
| 15 | `state = {"pose":[1.0,2.5,0.0],"scan":[],"front":None,"v":0,"w":0,"mode":"Waiting","trail":[],"distro":os.environ.get("ROS_DISTRO","unknown")}` | Shared dictionary for the dashboard: start pose, scan, front range, velocities, mode, trail and ROS distribution; None means no reading yet. |
| 16 | `lock = Lock()` | Create a lock to avoid concurrent access while ROS and HTTP run. |
| 18 | `class Simulator(Node):` | Define a new ROS node class by inheriting Node. |
| 19 | `def __init__(self):` | Constructor; called when Simulator() is created. |
| 20 | `super().__init__("simulated_robot")` | Initialize parent Node and name it simulated_robot. |
| 21 | `self.pose = (1., 2.5, 0.)` | Initial pose (x=1 m, y=2.5 m, heading=0 rad). |
| 22 | `self.v = self.w = 0.` | Start with both velocities zero. |
| 23 | `self.last = 0.` | Last command time starts at zero. |
| 24 | `self.scan_pub = self.create_publisher(LaserScan, "/scan", 10)` | Create LaserScan publisher on /scan, with queue history depth 10. |
| 25 | `self.create_subscription(Twist, "/cmd_vel", self.on_cmd, 10)` | Subscribe to Twist on /cmd_vel; call on_cmd each time a message is received; depth 10. |
| 26 | `self.create_timer(0.1, self.tick)` | Call tick every 0.1 s (10 Hz). |
| 27 | `self.trail = []` | Empty list of travelled positions. |
| 29 | `def on_cmd(self, msg):` | Callback receives a Twist message named msg. |
| 30 | `self.v, self.w = msg.linear.x, msg.angular.z` | Extract desired linear x velocity and angular z velocity. |
| 31 | `self.last = monotonic()` | Record when the command arrived. |
| 33 | `def tick(self):` | Define the timer callback. |
| 34 | `if monotonic()-self.last > 0.5:` | If the last command is more than half a second old... |
| 35 | `self.v = self.w = 0.` | Stop motion until a new command arrives. |
| 36 | `self.pose = step_pose(self.pose, self.v, self.w, 0.1)` | Integrate the virtual robot's pose for 0.1 s. |
| 37 | `x,y,theta = self.pose` | Unpack new position and heading. |
| 38 | `ranges = scan_distances(x,y,theta)` | Generate a synthetic LiDAR scan. |
| 39 | `msg = LaserScan()` | Create an empty LaserScan message object. |
| 40 | `msg.header.stamp = self.get_clock().now().to_msg()` | Timestamp it using this ROS node's clock. |
| 41 | `msg.header.frame_id = "base_laser"` | Label the sensor reference frame base_laser; this alone does not publish TF. |
| 42 | `msg.angle_min, msg.angle_max = ANGLES[0], ANGLES[-1]` | Assign smallest and largest scan angles from the first and last elements. |
| 43 | `msg.angle_increment = ANGLES[1]-ANGLES[0]` | Angular step between neighboring rays. |
| 44 | `msg.range_min, msg.range_max = 0.02, MAX_RANGE` | Declare valid sensor range minimum and maximum. |
| 45 | `msg.scan_time = 0.1` | Declare nominal scan period of 0.1 s. |
| 46 | `msg.ranges = ranges` | Put the computed distances in the message. |
| 47 | `self.scan_pub.publish(msg)` | Publish scan so subscribers can receive it. |
| 48 | `self.trail = (self.trail+[[x,y]])[-600:]` | Append new x,y to the trajectory and keep only the last 600 points. |
| 49 | `with lock:` | Acquire shared-data lock before updating dashboard state. |
| 50 | `state.update(pose=list(self.pose), scan=ranges, trail=self.trail.copy())` | Save pose, scan, and a copy of the trail. |
| 52 | `class ObstacleAvoidance(Node):` | Define the controller as another ROS node. |
| 53 | `def __init__(self):` | Constructor initializes the controller. |
| 54 | `super().__init__("obstacle_avoidance")` | Set its ROS node name. |
| 55 | `self.turn = 0` | Zero means not currently committed to a turn. |
| 56 | `self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)` | Publisher sends Twist commands on /cmd_vel. |
| 57 | `self.create_subscription(LaserScan, "/scan", self.on_scan, 10)` | Subscriber receives scans on /scan and calls on_scan. |
| 59 | `def on_scan(self, msg):` | Define the incoming-scan callback. |
| 60 | `v,w,self.turn,front = decide(msg.ranges,self.turn)` | Run decide using current ranges and remembered turn; unpack v, w, turn and front distance. |
| 61 | `cmd = Twist()` | Construct a new Twist message. |
| 62 | `cmd.linear.x, cmd.angular.z = v,w` | Set commanded forward speed and yaw rotation. |
| 63 | `self.cmd_pub.publish(cmd)` | Publish the command back to the robot. |
| 64 | `with lock:` | Lock the shared dashboard state. |
| 65 | `state.update(front=front,v=v,w=w,mode="Turning" if self.turn else "Moving forward")` | Store front range, command velocities and the controller mode. |
| 67 | `class Dashboard(BaseHTTPRequestHandler):` | Define the HTTP request handler (not a ROS node). |
| 68 | `def do_GET(self):` | The HTTP server calls this method when the browser sends GET. |
| 69 | `if self.path == "/state":` | If the requested URL path is /state... |
| 70 | `with lock:` | Read shared state under the lock. |
| 71 | `data = json.dumps({**state,"obstacles":OBSTACLES,"size":[WIDTH,HEIGHT],"angles":ANGLES}).encode()` | Merge state with map data and angles; JSON-serialize and encode as bytes. |
| 72 | `typ = "application/json"` | Inform the browser that the response is JSON. |
| 73 | `elif self.path == "/":` | Otherwise, if the browser requests the main page... |
| 74 | `data = Path(__file__).with_name("dashboard.html").read_bytes()` | Load dashboard.html located beside this Python script. |
| 75 | `typ = "text/html; charset=utf-8"` | Tell the browser this is UTF-8 HTML. |
| 76 | `else:` | Any other URL is unknown. |
| 77 | `self.send_error(404)` | Return HTTP 404 (not found). |
| 78 | `return` | Exit this request. |
| 79 | `self.send_response(200)` | Return HTTP 200 (success). |
| 80 | `self.send_header("Content-Type",typ)` | Set the response type. |
| 81 | `self.send_header("Cache-Control","no-store")` | Prevent browser caching of the dynamic response. |
| 82 | `self.end_headers()` | Finish HTTP headers. |
| 83 | `self.wfile.write(data)` | Write the response bytes to the connection. |
| 84 | `def log_message(self,*args):` | Override the method that logs HTTP requests; *args accepts arbitrary arguments. |
| 85 | `pass` | pass means intentionally do nothing, avoiding console spam. |
| 87 | `def main():` | Define the application entry function. |
| 88 | `rclpy.init()` | Initialize ROS 2 communication. |
| 89 | `sim = Simulator()` | Create the simulated robot node. |
| 90 | `controller = ObstacleAvoidance()` | Create the obstacle avoidance node. |
| 91 | `executor = SingleThreadedExecutor()` | Create the callback executor. |
| 92 | `executor.add_node(sim)` | Register the simulator with the executor. |
| 93 | `executor.add_node(controller)` | Register the controller too. |
| 94 | `server = ThreadingHTTPServer(("0.0.0.0",8000),Dashboard)` | Start an HTTP server on container network interfaces at port 8000; keep forwarding private. |
| 95 | `Thread(target=server.serve_forever,daemon=True).start()` | Start HTTP serving on a separate background thread. |
| 96 | `print("Open port 8000 (private) for the live robot demo.",flush=True)` | Print how to open the page; flush=True writes immediately. |
| 97 | `try:` | Begin the protected run block. |
| 98 | `executor.spin()` | Keep processing ROS callbacks until interrupted. |
| 99 | `except KeyboardInterrupt:` | Catch Ctrl+C (KeyboardInterrupt). |
| 100 | `pass` | Do nothing here; cleanup follows in finally. |
| 101 | `finally:` | Always run cleanup on exit. |
| 102 | `server.shutdown()` | Stop HTTP serving. |
| 103 | `server.server_close()` | Close the network socket. |
| 104 | `executor.shutdown()` | Stop the ROS executor. |
| 105 | `sim.destroy_node()` | Destroy the simulator node. |
| 106 | `controller.destroy_node()` | Destroy the controller node. |
| 107 | `if rclpy.ok():` | Check whether the ROS context still runs. |
| 108 | `rclpy.shutdown()` | Shut down ROS if needed. |
| 110 | `if __name__ == "__main__":` | Check whether this file is executed directly rather than imported. |
| 111 | `main()` | Run main only when executed directly. |

</details>

<details>
<summary><strong>model.py — 42 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `"""Small 2-D differential-drive and range sensor model (not Gazebo)."""` | Purpose: a simple virtual robot, not Gazebo. |
| 2 | `import math` | Loads mathematical functions such as sine and square root. |
| 4 | `WIDTH, HEIGHT = 8.0, 5.0` | Map dimensions, in metres. |
| 5 | `RADIUS = 0.23` | Robot's collision radius, in metres. |
| 6 | `OBSTACLES = [(3.1, 2.5, 0.52), (6.15, 3.6, 0.58), (5.3, 0.95, 0.4)]` | Three circular obstacles, each (x centre, y centre, radius). |
| 7 | `ANGLES = [math.radians(-90 + 3*i) for i in range(61)]` | Generate 61 LiDAR ray angles, from −90° to +90°, 3° apart; radians are used for calculations. |
| 8 | `MAX_RANGE = 6.0` | LiDAR can measure up to 6 m. |
| 10 | `def scan_distances(x, y, theta):` | Define the virtual LiDAR function; x and y are position, theta is heading. |
| 11 | `result = []` | Empty list for the distances. |
| 12 | `for a in ANGLES:` | Repeat for every LiDAR ray angle a. |
| 13 | `dx, dy = math.cos(theta+a), math.sin(theta+a)` | Convert the heading plus ray angle to a unit direction vector (dx, dy). |
| 14 | `hits = [MAX_RANGE]` | Begin with 6 m as the fallback distance. |
| 15 | `for p, d, limit in [(x, dx, WIDTH), (y, dy, HEIGHT)]:` | Check wall intersections separately along the x and y axes. |
| 16 | `if abs(d) > 1e-9:` | Ignore a ray component that is almost zero (prevents division by zero). |
| 17 | `t = ((limit if d > 0 else 0)-p)/d` | Find where that ray crosses the relevant near or far wall; d is direction and p is position. |
| 18 | `if t >= 0:` | Only accept intersections in front of the sensor. |
| 19 | `hits.append(t)` | Add that wall distance to the candidate hits. |
| 20 | `for ox, oy, r in OBSTACLES:` | Loop through every circular obstacle. |
| 21 | `cx, cy = ox-x, oy-y` | Vector from the robot to the obstacle centre. |
| 22 | `projection = cx*dx + cy*dy` | Project that vector onto the ray to find how far along it the centre lies. |
| 23 | `discriminant = r*r - (cx*cx + cy*cy - projection*projection)` | Compute whether the ray intersects the obstacle circle. |
| 24 | `if discriminant >= 0:` | A nonnegative discriminant means an intersection is possible. |
| 25 | `hit = projection - math.sqrt(discriminant)` | Calculate the closer intersection distance. |
| 26 | `if hit >= 0:` | Ignore intersections behind the ray origin. |
| 27 | `hits.append(hit)` | Add the obstacle distance. |
| 28 | `result.append(max(0.02, min(hits)))` | Store the nearest hit, limited to at least 2 cm. |
| 29 | `return result` | Return the full scan (61 distances). |
| 31 | `def decide(ranges, turn=0):` | Define reactive decision-making; turn remembers the previous direction, initially zero. |
| 32 | `"""The controller: front clearance + direction with more free space."""` | Documentation: compare front clearance and choose the freer side. |
| 33 | `front = min(ranges[22:39])` | Take the smallest distance in the front 17 rays; Python slices exclude the end index. |
| 34 | `if front < 0.72 or (turn and front < 0.90):` | Start turning below 0.72 m, or keep turning until front clearance reaches 0.90 m. |
| 35 | `if not turn:` | If no turn is already selected... |
| 36 | `turn = 1 if sum(ranges[40:]) >= sum(ranges[:21]) else -1` | Compare total left and right distances; choose +1 (left) or −1 (right). |
| 37 | `return 0.0, 1.1*turn, turn, front` | Return v=0, w=±1.1 rad/s, remembered turn and front distance. |
| 38 | `return 0.40, 0.0, 0, front` | Otherwise move forward at 0.40 m/s, no rotation, reset turn to zero. |
| 40 | `def step_pose(pose, v, w, dt):` | Define the pose integration function; dt is time step in seconds. |
| 41 | `x,y,theta = pose` | Unpack current x, y and heading. |
| 42 | `theta = (theta+w*dt+math.pi)%(2*math.pi)-math.pi` | Update angle using angular velocity times dt; wrap to −π to +π. |
| 43 | `nx, ny = x+v*dt*math.cos(theta), y+v*dt*math.sin(theta)` | Calculate candidate x and y from linear velocity, dt, cosine and sine. |
| 44 | `clear = RADIUS < nx < WIDTH-RADIUS and RADIUS < ny < HEIGHT-RADIUS` | Make sure the robot centre stays one radius away from the walls. |
| 45 | `clear = clear and all(math.hypot(nx-ox,ny-oy)>r+RADIUS for ox,oy,r in OBSTACLES)` | Also ensure it stays at least one robot radius from the surface of every obstacle. |
| 46 | `return (nx,ny,theta) if clear else (x,y,theta)` | If allowed, accept new position and heading; otherwise keep old position but new heading (idealized collision guard). |

</details>

<details>
<summary><strong>.devcontainer/devcontainer.json — 13 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `{` | Open JSON object (a configuration dictionary). |
| 2 | `"name": "ROS 2 Lyrical Mini Demo",` | Human-readable name for the development environment. |
| 3 | `"image": "ros:lyrical-ros-base",` | Use the official ROS base image tagged lyrical-ros-base; Linux and ROS are in this container. |
| 4 | `"forwardPorts": [` | Start list of ports to forward from remote environment. |
| 5 | `8000` | Forward port 8000 for our web dashboard. |
| 6 | `],` | End list. |
| 7 | `"portsAttributes": {` | Start configuration for specific forwarded ports. |
| 8 | `"8000": {` | Start settings for port 8000. |
| 9 | `"label": "Robot demo",` | Give it a recognizable name in the Ports tab. |
| 10 | `"onAutoForward": "notify"` | Notify the user when port is automatically forwarded. |
| 11 | `}` | Finish port settings. |
| 12 | `}` | Finish ports attributes. |
| 13 | `}` | Finish JSON object. |

</details>



## 6. Test without launching the ROS visualization

Stop the demo if desired. In the project folder:

```bash
python3 -m unittest -v test_learned_policy
```

- `-m` runs a Python module as a script.
- `unittest` is Python's built-in testing framework.
- `-v` is verbose (shows individual test names).
- `test_learned_policy` selects this project's test module (omit the .py extension).
- These tests validate the lightweight model/algorithm; they do not prove end-to-end ROS or Gazebo operation.

## 7. Simulator choice

This mini-project uses the existing lightweight Python simulator, with real ROS 2 message exchange. Gazebo is optional only for projects 1 and 2 in this repository. This keeps project 3 quick to run without additional installation.

## 8. Explain it in the interview

**After running and understanding the demo**, you could explain:

> I explored a simple example of robot learning using behavioral cloning. The programmed expert labels simulated LiDAR examples; a decision tree learns thresholds from them. A ROS node extracts front clearance, side clearance difference and previous-action memory, predicts an action, and publishes a Twist command. The trained policy is used at inference, not the teacher. It is an educational embodied-AI-inspired demo.

> I use ROS 2 Lyrical in a remote Linux container in GitHub Codespaces, accessed from my Windows laptop. I prepared this project with AI assistance to refresh and practice my ROS 2 skills.

Be precise: the pure Python tests passed during development; actual ROS 2 execution must be checked in your Codespace. Don't claim physical hardware, industrial validation or capabilities this example does not implement.

[Return to repository README](../README.md)
