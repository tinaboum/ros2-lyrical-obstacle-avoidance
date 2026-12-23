# Project 2 — ROS 2 A* path planning

> **Quick start:** Run this after opening the existing ROS 2 Lyrical Codespace. All commands, key concepts and line-by-line source explanations for this project are in this one guide. You do not need to install Ubuntu on your Windows laptop.

## 1. Execute — copy the whole block

If another project is running, click its terminal and press **Ctrl+C** first. Open the terminal in the repository folder (Codespaces normally starts there).

```bash
git pull
source /opt/ros/lyrical/setup.bash
echo "$ROS_DISTRO"
python3 path_demo.py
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
| `path_demo.py` | The entry-point script. Python automatically imports its helper files and starts the project. |
| `Ctrl+C` | Interrupt the running program; its shutdown code cleans up resources. |
| Port 8000 | The web dashboard's HTTP port, forwarded to your browser; not the ROS topic transport. |

## 2. What are we building?

The robot starts at (1, 2.5) m and navigates to (7.25, 3.75) m using A*. A global planner finds a route on a known map; the follower uses pose feedback to track the waypoints.

```text
astar_planner -- /plan (Path) --> path_follower
path_follower -- /cmd_vel (Twist) --> simulated_robot
simulated_robot -- /odom (Odometry) --> path_follower
simulated_robot publishes /scan (LaserScan); dashboard reads shared state through HTTP
```

| Node | Subscribes | Publishes |
|---|---|---|
| `astar_planner` | None | `/plan` (Path) |
| `path_follower` | `/plan` (Path), `/odom` (Odometry) | `/cmd_vel` (Twist) |
| `simulated_robot` | `/cmd_vel` (Twist) | `/scan` (LaserScan), `/odom` (Odometry) |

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
ros2 topic echo /odom --once
ros2 topic echo /plan --once --qos-durability transient_local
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

Start with `astar()` and `track()` in `path_planning.py`, then `GlobalPlanner`, `PathFollower`, and `OdomSimulator` in `path_demo.py`. A* is global planning; tracking is low-level velocity generation. The scan is visualized but the follower does not use it to replan around unknown obstacles.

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
<summary><strong>path_demo.py — 106 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `"""Three ROS 2 nodes: odometry simulation, A* global planner, waypoint controller."""` | Describes the three-node navigation demo. |
| 2 | `import math` | Mathematical functions for orientation conversion. |
| 3 | `from http.server import ThreadingHTTPServer` | Web server class for visualization. |
| 4 | `from pathlib import Path` | Locate the HTML file. |
| 5 | `from threading import Thread` | Run server independently of ROS. |
| 6 | `import rclpy` | Python ROS client library. |
| 7 | `from rclpy.node import Node` | ROS node base class. |
| 8 | `from rclpy.executors import SingleThreadedExecutor` | Sequential callback executor. |
| 9 | `from rclpy.qos import QoSProfile, DurabilityPolicy` | Imports QoS configuration and durability policy. |
| 10 | `from geometry_msgs.msg import Twist, PoseStamped` | Twist commands and PoseStamped waypoints. |
| 11 | `from nav_msgs.msg import Path as RosPath, Odometry` | Import navigation Path under alias RosPath (avoids confusing with pathlib.Path) and Odometry. |
| 12 | `from demo import Simulator, Dashboard, state, lock` | Reuse the existing simulator, HTTP handler and shared dashboard state/lock. |
| 13 | `from path_planning import START, GOAL, astar, track, distance` | Import start, goal, planner, tracker and distance function. |
| 15 | `class OdomSimulator(Simulator):` | Extend Simulator with odometry publishing. |
| 16 | `def __init__(self):` | Constructor called when instance is created. |
| 17 | `super().__init__()` | Call parent constructor, including /scan, /cmd_vel subscription and 10 Hz timer. |
| 18 | `self.odom_pub=self.create_publisher(Odometry,"/odom",10)` | Publish Odometry messages to /odom with depth 10. |
| 19 | `def tick(self):` | Override timer callback. |
| 20 | `super().tick()` | First perform regular simulation step from parent. |
| 21 | `x,y,theta=self.pose` | Unpack updated x, y and heading. |
| 22 | `msg=Odometry()` | Create standard Odometry message. |
| 23 | `msg.header.stamp=self.get_clock().now().to_msg()` | Timestamp it with ROS clock. |
| 24 | `msg.header.frame_id="map"` | Pose is expressed in the simulated map frame. |
| 25 | `msg.child_frame_id="base_link"` | Child frame label is base_link; this message alone is not a TF broadcast. |
| 26 | `msg.pose.pose.position.x=x` | Set the x coordinate. |
| 27 | `msg.pose.pose.position.y=y` | Set the y coordinate. |
| 28 | `msg.pose.pose.orientation.z=math.sin(theta/2)` | Convert planar yaw to quaternion z component. |
| 29 | `msg.pose.pose.orientation.w=math.cos(theta/2)` | Set quaternion w component (other components default to zero). |
| 30 | `msg.twist.twist.linear.x=self.v` | Set actual simulated forward speed. |
| 31 | `msg.twist.twist.angular.z=self.w` | Set actual simulated angular speed. |
| 32 | `self.odom_pub.publish(msg)` | Publish pose and velocities. |
| 34 | `PLAN_QOS=QoSProfile(depth=1,durability=DurabilityPolicy.TRANSIENT_LOCAL)` | Keep one most recent plan available to late subscribers while publisher exists (transient local). |
| 36 | `class GlobalPlanner(Node):` | Define planner node. |
| 37 | `def __init__(self):` | Constructor. |
| 38 | `super().__init__("astar_planner")` | Name node astar_planner. |
| 39 | `self.pub=self.create_publisher(RosPath,"/plan",PLAN_QOS)` | Publish navigation Path on /plan with matching QoS. |
| 40 | `self.route=astar(START,GOAL)` | Calculate route once using A* on the fixed map. |
| 41 | `self.timer=self.create_timer(0.5,self.publish_plan)` | Schedule a publication after 0.5 s. |
| 42 | `with lock:` | Protect dashboard state access. |
| 43 | `state.update(path=self.route, goal=GOAL, remaining=distance(START,GOAL))` | Save planned waypoints, goal and initial distance. |
| 44 | `def publish_plan(self):` | Define timer callback that publishes path. |
| 45 | `msg=RosPath()` | Instantiate ROS Path message. |
| 46 | `msg.header.frame_id="map"` | Set coordinate frame map. |
| 47 | `msg.header.stamp=self.get_clock().now().to_msg()` | Set timestamp. |
| 48 | `for x,y in self.route:` | Loop over every waypoint. |
| 49 | `p=PoseStamped()` | Create stamped pose for one waypoint. |
| 50 | `p.header=msg.header` | Reuse the path header. |
| 51 | `p.pose.position.x=x` | Set waypoint x. |
| 52 | `p.pose.position.y=y` | Set waypoint y. |
| 53 | `p.pose.orientation.w=1.0` | Set identity orientation (route follower calculates heading itself). |
| 54 | `msg.poses.append(p)` | Append pose to path message. |
| 55 | `self.pub.publish(msg)` | Publish all waypoints. |
| 56 | `self.get_logger().info(f"Planned {len(self.route)} waypoints")` | Print waypoint count to ROS log; f-string inserts computed length. |
| 57 | `self.timer.cancel()` | Cancel timer (route only needs to be sent once). |
| 59 | `class PathFollower(Node):` | Define the waypoint tracking ROS node. |
| 60 | `def __init__(self):` | Constructor. |
| 61 | `super().__init__("path_follower")` | Name node path_follower. |
| 62 | `self.route=[]` | Start with no route. |
| 63 | `self.index=0` | Start index at zero. |
| 64 | `self.cmd_pub=self.create_publisher(Twist,"/cmd_vel",10)` | Create velocity command publisher. |
| 65 | `self.create_subscription(RosPath,"/plan",self.on_plan,PLAN_QOS)` | Subscribe to path with same transient-local QoS, call on_plan. |
| 66 | `self.create_subscription(Odometry,"/odom",self.on_odom,10)` | Subscribe to /odom, call on_odom when updated. |
| 67 | `def on_plan(self,msg):` | Callback receives path message. |
| 68 | `self.route=[(p.pose.position.x,p.pose.position.y) for p in msg.poses]` | Extract list of x,y from each stamped pose. |
| 69 | `self.index=1` | First waypoint is start; target the next one. |
| 70 | `def on_odom(self,msg):` | Odometry callback. |
| 71 | `if not self.route: return` | If there is no plan yet, return immediately. |
| 72 | `p,q=msg.pose.pose.position,msg.pose.pose.orientation` | Read pose position and orientation (quaternion). |
| 73 | `theta=math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))` | Convert quaternion to planar heading yaw using atan2. |
| 74 | `v,w,self.index=track((p.x,p.y,theta),self.route,self.index)` | Pass pose, route and current index into waypoint-tracking function. |
| 75 | `cmd=Twist()` | Create Twist. |
| 76 | `cmd.linear.x,cmd.angular.z=v,w` | Fill linear x and angular z with calculated commands. |
| 77 | `self.cmd_pub.publish(cmd)` | Publish robot commands. |
| 78 | `reached=self.index>=len(self.route)` | Record whether we have consumed all waypoints. |
| 79 | `with lock:` | Protect shared dashboard data. |
| 80 | `state.update(v=v,w=w,remaining=distance((p.x,p.y),GOAL),` | Save command velocities and remaining straight-line distance to goal. |
| 81 | `mode="Goal reached" if reached else "Tracking path")` | Set controller mode based on whether the goal is reached. |
| 83 | `class PathDashboard(Dashboard):` | Extend the existing dashboard handler. |
| 84 | `def do_GET(self):` | Handle browser GET request. |
| 85 | `if self.path!="/":` | If URL is not the homepage... |
| 86 | `return super().do_GET()` | Delegate to the parent handler (including /state). |
| 87 | `data=Path(__file__).with_name("path_dashboard.html").read_bytes()` | Read the path project's HTML page. |
| 88 | `self.send_response(200)` | Return success status 200. |
| 89 | `self.send_header("Content-Type","text/html; charset=utf-8")` | Declare HTML response with UTF-8. |
| 90 | `self.send_header("Cache-Control","no-store")` | Prevent stale cached response. |
| 91 | `self.end_headers()` | Finish response headers. |
| 92 | `self.wfile.write(data)` | Send page bytes. |
| 94 | `def main():` | Main app function. |
| 95 | `rclpy.init()` | Initialize ROS 2 context. |
| 96 | `sim,planner,follower=OdomSimulator(),GlobalPlanner(),PathFollower()` | Create simulator, planner and follower nodes. |
| 97 | `executor=SingleThreadedExecutor()` | Make executor for their callbacks. |
| 98 | `for node in (sim,planner,follower): executor.add_node(node)` | Register all three nodes in the executor. |
| 99 | `server=ThreadingHTTPServer(("0.0.0.0",8000),PathDashboard)` | Create web server on port 8000. |
| 100 | `Thread(target=server.serve_forever,daemon=True).start()` | Start server in a daemon background thread. |
| 101 | `print("A* path planning demo: open private port 8000.",flush=True)` | Print browser instructions. |
| 102 | `try:` | Begin protected execution. |
| 103 | `executor.spin()` | Run callbacks continuously. |
| 104 | `except KeyboardInterrupt:` | Catch Ctrl+C. |
| 105 | `pass` | Continue to cleanup. |
| 106 | `finally:` | Finally block runs on shutdown. |
| 107 | `server.shutdown()` | Stop web server. |
| 108 | `server.server_close()` | Release web socket. |
| 109 | `executor.shutdown()` | Stop executor. |
| 110 | `for node in (sim,planner,follower): node.destroy_node()` | Destroy each ROS node. |
| 111 | `if rclpy.ok(): rclpy.shutdown()` | Shut down initialized ROS context if still active. |
| 113 | `if __name__=="__main__": main()` | Execute main only if the file is launched directly. |

</details>

<details>
<summary><strong>path_planning.py — 72 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `"""A* global planning and waypoint tracking on the demo's known static map."""` | Explains the file's goal: A* and waypoint tracking on a known map. |
| 2 | `import heapq` | heapq is Python's priority queue library. |
| 3 | `import math` | Mathematical functions for distances and angles. |
| 4 | `from model import WIDTH, HEIGHT, OBSTACLES, RADIUS` | Import the map dimensions, obstacles and robot radius. |
| 6 | `START = (1.0, 2.5)` | Start in metres: x=1, y=2.5. |
| 7 | `GOAL = (7.25, 3.75)` | Destination in metres. |
| 8 | `RESOLUTION = 0.25` | Each planning grid cell is 0.25 m wide. |
| 9 | `CLEARANCE = RADIUS + 0.20` | Inflate obstacles by robot radius plus an extra 20 cm. |
| 11 | `def distance(a, b):` | Define a helper for distance between points a and b. |
| 12 | `return math.hypot(a[0]-b[0], a[1]-b[1])` | Euclidean distance using hypot (square root of dx²+dy²). |
| 14 | `def segment_clear(a, b):` | Define a function checking whether a straight path segment is clear. |
| 15 | `"""Check the whole segment against the boundary and inflated obstacles."""` | Documentation: check walls and inflated obstacles along the whole segment. |
| 16 | `for x,y in (a,b):` | Loop over the segment's beginning and end. |
| 17 | `if not (CLEARANCE <= x <= WIDTH-CLEARANCE and CLEARANCE <= y <= HEIGHT-CLEARANCE):` | Check whether either endpoint violates the wall clearance. |
| 18 | `return False` | Reject an unsafe segment. |
| 19 | `dx,dy=b[0]-a[0],b[1]-a[1]` | Compute x,y differences between endpoints. |
| 20 | `length_sq=dx*dx+dy*dy` | Squared segment length. |
| 21 | `for x,y,r in OBSTACLES:` | For each circular obstacle... |
| 22 | `t=0 if length_sq==0 else max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/length_sq))` | Find the closest location along the segment to its centre; constrain t between 0 and 1, handle zero-length segment. |
| 23 | `closest=(a[0]+t*dx,a[1]+t*dy)` | Convert t into the closest x,y point on the segment. |
| 24 | `if distance((x,y),closest)<r+CLEARANCE:` | If that point lies inside the inflated obstacle radius... |
| 25 | `return False` | Reject the segment. |
| 26 | `return True` | Otherwise the segment is clear. |
| 28 | `def astar(start=START, goal=GOAL):` | Define the A* planner with the default start and goal. |
| 29 | `"""Find a route through an 8-connected grid using f = g + h."""` | Documentation: choose grid routes using g+h. |
| 30 | `def grid(p): return tuple(round(v/RESOLUTION) for v in p)` | Convert world coordinates (metres) to nearest integer grid indices. |
| 31 | `def world(p): return tuple(v*RESOLUTION for v in p)` | Convert grid indices back to metres. |
| 32 | `first,last=grid(start),grid(goal)` | Obtain the first and last grid nodes. |
| 33 | `if not segment_clear(start,world(first)) or not segment_clear(goal,world(last)):` | Ensure the connections from start and goal to their grid cells are safe. |
| 34 | `raise ValueError("Start or goal is blocked")` | Report an error if a start/goal connection is blocked. |
| 35 | `queue=[(0,first)]` | Initialize the priority queue with the start (priority 0). |
| 36 | `cost={first:0.0}` | Dictionary: best distance cost to a node; start cost is zero. |
| 37 | `parent={}` | Dictionary to store the previous node on each route. |
| 38 | `while queue:` | Continue while there are candidates to explore. |
| 39 | `_,node=heapq.heappop(queue)` | Pop the candidate with the lowest priority; _ ignores the priority value. |
| 40 | `if node==last:` | Check if we found the target grid node. |
| 41 | `chain=[node]` | Begin rebuilding the route at the goal. |
| 42 | `while chain[-1]!=first: chain.append(parent[chain[-1]])` | Follow the parent links backward to the start. |
| 43 | `route=[world(p) for p in reversed(chain)]` | Reverse the list and convert grid coordinates to metres. |
| 44 | `route[0],route[-1]=start,goal` | Restore the exact requested start and goal. |
| 45 | `# Remove unnecessary intermediate waypoints where direct visibility is safe.` | Comment: remove needless intermediate waypoints. |
| 46 | `compact=[route[0]]` | Start the smoothed route at the first point. |
| 47 | `i=0` | i is the index of the current waypoint. |
| 48 | `while i<len(route)-1:` | Repeat until the final point is reached. |
| 49 | `j=len(route)-1` | Try connecting directly to the last waypoint. |
| 50 | `while j>i+1 and not segment_clear(route[i],route[j]): j-=1` | If blocked, try progressively nearer waypoints. |
| 51 | `if not segment_clear(route[i],route[j]):` | Double-check the chosen connection. |
| 52 | `raise ValueError("No safe path segment")` | Raise an error if no safe segment is available. |
| 53 | `compact.append(route[j])` | Add the chosen waypoint. |
| 54 | `i=j` | Advance to that waypoint in the original route. |
| 55 | `return compact` | Return the shortened route. |
| 56 | `for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):` | Try four straight and four diagonal neighboring cells. |
| 57 | `nxt=(node[0]+dx,node[1]+dy)` | Calculate the neighboring grid coordinate. |
| 58 | `a,b=world(node),world(nxt)` | Convert current and next cells into metres. |
| 59 | `if not segment_clear(a,b): continue` | Skip neighbors with a blocked segment. |
| 60 | `new_cost=cost[node]+distance(a,b)` | Calculate new accumulated distance (g). |
| 61 | `if new_cost < cost.get(nxt,math.inf):` | Compare against the best known cost; infinity means not previously visited. |
| 62 | `cost[nxt]=new_cost` | Record the improved cost. |
| 63 | `parent[nxt]=node` | Remember the parent for route reconstruction. |
| 64 | `heapq.heappush(queue,(new_cost+distance(b,world(last)),nxt))` | Add candidate with priority g+h (distance to goal is h). |
| 65 | `raise ValueError("No path found")` | If no candidate succeeds, raise No path found. |
| 67 | `def track(pose, route, index):` | Define the waypoint tracking controller. |
| 68 | `"""Waypoint controller. Stop at the goal; rotate before driving if misaligned."""` | Documentation: stop at goal and align heading first. |
| 69 | `x,y,theta=pose` | Unpack current robot pose. |
| 70 | `while index<len(route) and distance((x,y),route[index])<0.10:` | While close enough (within 10 cm) to the current waypoint... |
| 71 | `index+=1` | Select the next waypoint. |
| 72 | `if index>=len(route): return 0.0,0.0,index` | If there are no waypoints left, return zero velocities. |
| 73 | `tx,ty=route[index]` | Read the target waypoint position. |
| 74 | `e=(math.atan2(ty-y,tx-x)-theta+math.pi)%(2*math.pi)-math.pi` | Compute target heading minus current heading, normalized to ±π. |
| 75 | `w=max(-1.4,min(1.4,2.5*e))` | Apply proportional angular control and clamp rotation to ±1.4 rad/s. |
| 76 | `v=0.0 if abs(e)>0.30 else min(0.42,1.5*distance((x,y),(tx,ty)))*(1-abs(e)/0.35)` | Stop translation for large heading error; otherwise slow near goal and while misaligned. |
| 77 | `return v,w,index` | Return forward velocity, yaw velocity and updated waypoint index. |

</details>

<details>
<summary><strong>path_dashboard.html — 30 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `<!doctype html>` | Declare HTML5 document format. |
| 2 | `<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ROS 2 A* Path Planning</title>` | Start HTML in English; head sets UTF-8 encoding, responsive mobile viewport, and browser tab title. |
| 3 | `<style>` | Start CSS styles. |
| 4 | `*{box-sizing:border-box}body{margin:0;background:#fcfafb;color:#1f1b20;font:15px Inter,system-ui,sans-serif}main{max-width:970px;margin:auto;padding:32px}h1{letter-spacing:-.035em;font-size:clamp(22px,4vw,35px);margin:0 0 5px}p{color:#6f646a;margin:8px 0 22px}.board{box-shadow:0 8px 24px #1f1b2008;background:#ffffff;border:1px solid #e8dce1;border-radius:14px;padding:10px}canvas{display:block;width:100%;height:auto;border-radius:8px}.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin-top:14px}.stat{background:#ffffff;border:1px solid #e8dce1;border-radius:10px;padding:12px}small{display:block;color:#6f646a;margin-bottom:5px}strong{font-size:20px;color:#1f1b20}.flow{font:13px monospace;color:#8d4158;padding:15px 0;overflow-wrap:anywhere}.offline{color:#a3384c}` | CSS defines appearance, not ROS behavior. * sets border-box sizing; body sets blush/off-white background and charcoal font; main limits width; h1 and p style text; .board styles the simulation card; canvas scales the drawing; .stats uses responsive CSS grid; .stat, small, strong and .flow style metrics/labels; .offline colors connection errors. # followed by hex digits is a color. |
| 5 | `</style></head><body><main>` | Close style and head; begin body and main content. |
| 6 | `<div style="font-size:11px;letter-spacing:.13em;font-weight:700;color:#90536a;margin-bottom:8px">TINHINENE.B · EMBEDDED SYSTEMS &amp; ROBOTICS</div><h1>A* autonomous path planning</h1><p id="status">Connecting to the ROS 2 demo…</p>` | Show portfolio name, project heading and status text. id=status lets JavaScript update the corresponding element. |
| 7 | `<div class="board"><canvas width="800" height="500" id="world"></canvas></div>` | Create a canvas element of 800×500 internal pixels for drawing the virtual world. |
| 8 | `<div class="stats"><div class="stat"><small>Distance to goal</small><strong id="front">—</strong></div><div class="stat"><small>Linear velocity</small><strong id="v">—</strong></div><div class="stat"><small>Angular velocity</small><strong id="w">—</strong></div><div class="stat"><small>Controller state</small><strong id="mode">—</strong></div></div>` | Build live metric cards with IDs that JavaScript can update. |
| 9 | `<div class="flow" id="flow">astar_planner → /plan → path_follower → /cmd_vel → simulated_robot → /odom</div>` | Display the actual ROS message flow for this project. |
| 10 | `<p id="description">Dashed rose = planned A* route; sage = travelled trajectory. Known static map with inflated obstacle clearance. Real ROS 2 messages; lightweight 2-D simulation, not Gazebo or Nav2.</p>` | Explain route/trajectory or simulation limitations. |
| 11 | `</main><script>` | Close main section and start JavaScript. |
| 12 | `const c=document.getElementById('world'),ctx=c.getContext('2d'),$=id=>document.getElementById(id);` | const declares constants. c finds canvas by ID, ctx is 2D drawing context and $ is short function to find an element by ID. |
| 13 | `const px=x=>x*100,py=y=>500-y*100;` | Arrow functions convert metres to pixels: x times 100, y inverted because screen y increases downward. |
| 14 | `function render(s){` | Define render(s), called with JSON simulator state. |
| 15 | `ctx.fillStyle='#fcfafb';ctx.fillRect(0,0,800,500);` | Select off-white fill and repaint the full canvas. |
| 16 | `ctx.strokeStyle='#eee3e7';ctx.lineWidth=1;for(let x=0;x<=800;x+=50){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,500);ctx.stroke()}for(let y=0;y<=500;y+=50){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(800,y);ctx.stroke()}` | Select pale grid color; two loops draw vertical and horizontal gridlines every 50 pixels. |
| 17 | `ctx.strokeStyle='#aa939e';ctx.lineWidth=4;ctx.strokeRect(2,2,796,496);` | Set border stroke color/width and draw the room boundary. |
| 18 | `for(const [x,y,r] of s.obstacles){ctx.beginPath();ctx.arc(px(x),py(y),px(r),0,Math.PI*2);ctx.fillStyle='#b8a6af';ctx.fill();ctx.strokeStyle='#88747e';ctx.stroke()}` | For each circular obstacle tuple (x,y,r), open a path, draw circle, fill in muted gray, outline it. |
| 19 | `const [x,y,t]=s.pose;` | Unpack robot's x, y and heading t. |
| 20 | `if(s.path && s.path.length){ctx.beginPath();ctx.moveTo(px(s.path[0][0]),py(s.path[0][1]));for(const p of s.path)ctx.lineTo(px(p[0]),py(p[1]));ctx.setLineDash([8,5]);ctx.strokeStyle='#a54d6b';ctx.lineWidth=3;ctx.stroke();ctx.setLineDash([])}` | If there is a planned route, draw it as rose dashed line, then restore solid line style. |
| 21 | `if(s.goal){const [gx,gy]=s.goal;ctx.beginPath();ctx.arc(px(gx),py(gy),12,0,Math.PI*2);ctx.fillStyle='#a54d6b';ctx.fill();ctx.fillStyle='#1f1b20';ctx.font='bold 13px sans-serif';ctx.fillText('GOAL',px(gx)-19,py(gy)-20)}` | If a goal exists, draw its marker and the GOAL label. |
| 22 | `ctx.lineWidth=1;ctx.strokeStyle='#b2648538';` | Set thin translucent rose strokes for sensor rays. |
| 23 | `for(let i=0;i<s.scan.length;i++){if(i%2)continue;let a=t+s.angles[i],r=s.scan[i];ctx.beginPath();ctx.moveTo(px(x),py(y));ctx.lineTo(px(x+r*Math.cos(a)),py(y+r*Math.sin(a)));ctx.stroke()}` | For each scan distance, draw only alternate rays for clarity. Combine heading and ray angle; use cosine/sine to compute ray endpoint. Draw a line from robot to hit point. |
| 24 | `if(s.trail.length){ctx.beginPath();ctx.moveTo(px(s.trail[0][0]),py(s.trail[0][1]));for(const p of s.trail)ctx.lineTo(px(p[0]),py(p[1]));ctx.strokeStyle='#526f66';ctx.lineWidth=2;ctx.stroke()}` | If trail has points, connect them as a sage-colored line. |
| 25 | `ctx.save();ctx.translate(px(x),py(y));ctx.rotate(-t);ctx.fillStyle='#e7a6b8';ctx.strokeStyle='#985369';ctx.lineWidth=2;ctx.beginPath();ctx.arc(0,0,23,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.fillStyle='#1f1b20';ctx.fillRect(-15,-26,26,7);ctx.fillRect(-15,19,26,7);ctx.fillStyle='#1f1b20';ctx.beginPath();ctx.moveTo(20,0);ctx.lineTo(0,-9);ctx.lineTo(0,9);ctx.closePath();ctx.fill();ctx.restore();` | Save canvas coordinate state; translate origin to robot centre, rotate by negative heading due to screen direction; draw rose circular body, two dark wheel rectangles and a triangular heading indicator; restore canvas state. |
| 26 | `$('status').textContent='ROS 2 '+s.distro+' • '+(s.backend \|\| 'Live 2-D simulation')+(s.waiting?' — waiting for sensor data':'');$('status').className='';if(s.backend==='Gazebo Jetty'){ $('flow').textContent='astar_planner → /plan → path_follower → /cmd_vel → Gazebo → /odom'; $('description').textContent='Dashed rose = planned A* route; sage = travelled trajectory. Gazebo physics with world-frame ground-truth odometry; known static map, not Nav2.'; }` | Update ROS distribution, backend and waiting status; when Gazebo is active, replace flow and description with the Gazebo-specific description. |
| 27 | `$('front').textContent=s.remaining==null?'—':s.remaining.toFixed(2)+' m';$('v').textContent=s.v.toFixed(2)+' m/s';$('w').textContent=s.w.toFixed(2)+' rad/s';$('mode').textContent=s.mode;` | Update front range or remaining distance, linear speed, yaw speed and predicted/controller mode. toFixed formats decimals; ternary condition displays a dash for missing data. |
| 28 | `}` | End render function. |
| 29 | `async function poll(){try{let r=await fetch('/state',{cache:'no-store'});if(!r.ok)throw Error('offline');render(await r.json())}catch(e){$('status').textContent='Connection lost — start path_demo.py to reconnect';$('status').className='offline'}finally{setTimeout(poll,100)}}poll();` | Define asynchronous polling: fetch /state without cache, check HTTP reply, parse JSON and redraw; on error show connection lost; finally schedule next poll in 100 ms. Call poll once to start. |
| 30 | `</script></body></html>` | Close JavaScript, body and HTML document. |

</details>

<details>
<summary><strong>test_path_planning.py — 27 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `import unittest` | Import Python testing framework. |
| 2 | `from path_planning import astar, segment_clear, START, GOAL, track, distance` | Import A* and its relevant planning helpers. |
| 3 | `from model import step_pose, OBSTACLES, RADIUS` | Import the motion function and obstacles for safety checks. |
| 4 | `import math` | Import math. |
| 6 | `class PlannerTests(unittest.TestCase):` | Group planner tests. |
| 7 | `def test_path(self):` | Define test that checks generated route. |
| 8 | `route=astar()` | Run A* using default start/goal. |
| 9 | `self.assertEqual(route[0],START)` | Verify path starts correctly. |
| 10 | `self.assertEqual(route[-1],GOAL)` | Verify path ends at correct goal. |
| 11 | `self.assertGreater(len(route),2)` | Check at least one intermediate waypoint exists. |
| 12 | `for a,b in zip(route,route[1:]):` | zip pairs each route point with its successor. |
| 13 | `self.assertTrue(segment_clear(a,b))` | Assert every path segment is clear. |
| 14 | `def test_blocked_goal(self):` | Test blocked goal behavior. |
| 15 | `with self.assertRaises(ValueError):` | Expect ValueError when planning to an impossible destination. |
| 16 | `astar(goal=OBSTACLES[0][:2])` | Use the centre of the first obstacle as goal. |
| 17 | `def test_reaches_goal(self):` | Test the controller actually reaches goal in lightweight simulation. |
| 18 | `route=astar()` | Calculate route. |
| 19 | `pose=(*START,0.)` | Combine start x,y with heading 0. |
| 20 | `index=1` | Begin at second waypoint. |
| 21 | `for i in range(1600):` | Allow up to 1,600 motion steps. |
| 22 | `v,w,index=track(pose,route,index)` | Compute velocities and next waypoint index. |
| 23 | `pose=step_pose(pose,v,w,0.1)` | Advance pose by 0.1 s. |
| 24 | `self.assertTrue(all(math.hypot(pose[0]-x,pose[1]-y)>r+RADIUS for x,y,r in OBSTACLES))` | Check robot stays clear of obstacles. |
| 25 | `if index>=len(route):break` | Break loop when all waypoints reached. |
| 26 | `self.assertEqual(index,len(route))` | Check final index equals route length. |
| 27 | `self.assertLess(distance(pose[:2],GOAL),0.10)` | Check final position lies within 10 cm of goal. |
| 29 | `if __name__=='__main__':unittest.main()` | Execute tests when file is run as a script. |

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
python3 -m unittest -v test_path_planning
```

- `-m` runs a Python module as a script.
- `unittest` is Python's built-in testing framework.
- `-v` is verbose (shows individual test names).
- `test_path_planning` selects this project's test module (omit the .py extension).
- These tests validate the lightweight model/algorithm; they do not prove end-to-end ROS or Gazebo operation.

## 7. Optional: Gazebo Jetty (same project, different simulator)

Keep the simple command in section 1 as your reliable starting point. The optional Gazebo runtime needs acceptance testing in your real Codespace; it is heavier and does not open a desktop GUI in headless mode. Only install if you have time and available Codespaces quota. Stop the current demo first.

```bash
git pull
source /opt/ros/lyrical/setup.bash
apt-get update
apt-get install -y ros-lyrical-ros-gz
bash run_gazebo.sh plan
```

If the terminal user is not root and installation reports insufficient permissions, prefix the two apt-get commands with `sudo` (run with administrator privileges in the remote container). There is no installation on Windows.

| Word | Meaning |
|---|---|
| `apt-get` | Linux package manager's command-line program. |
| `update` | Refresh package indexes. |
| `install` | Download and install package and dependencies. |
| `-y` | Automatically confirm the installation prompt. |
| `ros-lyrical-ros-gz` | ROS 2 Lyrical's Gazebo integration packages, including the bridge. |
| `bash` | Bash shell; execute the shell script. |
| `run_gazebo.sh` | Starts Gazebo headless, ros_gz_bridge, and Python controller/dashboard, and stops processes on exit. |
| `plan` | Mode flag for A* path planning. |

Gazebo replaces our Python physics/sensor simulator. The bridge translates Gazebo scan and odometry messages into ROS 2 types; it translates `/cmd_vel` in the reverse direction. The dashboard still shows the simulation in your browser. World-frame simulated odometry is ground truth, not encoder estimation.

```text
Gazebo -- scan + odom --> ros_gz_bridge --> ROS controller
Gazebo <-- velocity ---- ros_gz_bridge <-- /cmd_vel
```

<details>
<summary><strong>run_gazebo.sh — 29 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `#!/usr/bin/env bash` | Shebang selects Bash when the script is executed directly. |
| 2 | `set -eo pipefail` | -e exits on errors; -o pipefail reports pipeline errors too. |
| 3 | `cd "$(dirname "$0")"` | Move into folder containing this script; $0 is script path, dirname removes filename. |
| 4 | `mode="${1:-avoid}"` | First argument ($1) chooses mode; use avoid when no argument. |
| 5 | `if [[ "$mode" != avoid && "$mode" != plan ]]; then` | [[ ... ]] checks the argument; != is not equal, && means AND. |
| 6 | `echo "Usage: bash run_gazebo.sh avoid\|plan" >&2` | Print allowed modes to standard error (>&2). |
| 7 | `exit 2` | Exit with error code 2. |
| 8 | `fi` | End conditional. |
| 9 | `source /opt/ros/lyrical/setup.bash` | Load Lyrical environment before using ROS and gz commands. |
| 10 | `command -v gz >/dev/null \|\| { echo "Install ros-lyrical-ros-gz first (see GAZEBO.md)."; exit 1; }` | Check that gz is installed; silently discard command search output, otherwise print installation advice and exit. |
| 11 | `pids=()` | Create empty Bash array for process IDs. |
| 12 | `cleanup() {` | Define cleanup function. |
| 13 | `for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null \|\| true; done` | Ask each background process to terminate; ignore errors if already stopped. |
| 14 | `wait 2>/dev/null \|\| true` | Wait for cleanup without printing errors. |
| 15 | `}` | End function. |
| 16 | `trap cleanup EXIT` | Register cleanup on normal or error exit. |
| 17 | `trap 'exit 130' INT` | Ctrl+C (INT) causes exit status 130 and cleanup. |
| 18 | `trap 'exit 143' TERM` | TERM signal causes exit 143 and cleanup. |
| 19 | `export LIBGL_ALWAYS_SOFTWARE=1` | Request software OpenGL rendering for a remote machine without dedicated GPU. |
| 20 | `gz sim -s -r --headless-rendering gazebo/lab.sdf &` | Start Gazebo server only (-s), unpaused (-r), headless rendering, using world file; & runs in background. |
| 21 | `pids+=("$!")` | Save PID of the most recent background process ($!). |
| 22 | `ros2 run ros_gz_bridge parameter_bridge \` | Start the ROS-Gazebo bridge, and continue arguments across lines using backslash. |
| 23 | `'/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan' \` | Bridge /scan, Gazebo LaserScan → ROS LaserScan; [ means Gazebo-to-ROS direction. |
| 24 | `'/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry' \` | Bridge /odom, Gazebo Odometry → ROS Odometry. |
| 25 | `'/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist' &` | Bridge /cmd_vel, ROS Twist → Gazebo Twist; ] means ROS-to-Gazebo direction; background process. |
| 26 | `pids+=("$!")` | Save bridge PID. |
| 27 | `python3 gazebo_demo.py "$mode" &` | Start Python controller/dashboard with chosen mode in background. |
| 28 | `pids+=("$!")` | Save Python process PID. |
| 29 | `wait -n` | Wait for any child to exit; then cleanup stops others. |

</details>

<details>
<summary><strong>gazebo_demo.py — 108 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `"""Optional Gazebo backend: the ROS controller stays in Python; physics runs in Gazebo."""` | Describes optional use of Gazebo for physics rather than Python movement. |
| 2 | `import argparse` | argparse reads command-line arguments. |
| 3 | `import math` | Math functions for scan sanitization and heading. |
| 4 | `from http.server import ThreadingHTTPServer` | HTTP server. |
| 5 | `from threading import Thread` | Background thread to serve web dashboard. |
| 6 | `import rclpy` | ROS Python client. |
| 7 | `from rclpy.node import Node` | ROS node base class. |
| 8 | `from rclpy.executors import SingleThreadedExecutor` | Executor handles callbacks. |
| 9 | `from rclpy.qos import qos_profile_sensor_data` | Sensor-data QoS uses best-effort subscription suitable for frequent scans. |
| 10 | `from sensor_msgs.msg import LaserScan` | LiDAR ROS message. |
| 11 | `from nav_msgs.msg import Odometry` | Odometry ROS message. |
| 12 | `from geometry_msgs.msg import Twist` | Twist ROS message. |
| 13 | `from demo import Dashboard, state, lock` | Reuse web handler, dashboard state and shared lock. |
| 14 | `from model import ANGLES, MAX_RANGE, decide` | Reuse scan angles, maximum distance and avoidance decision. |
| 15 | `from path_demo import GlobalPlanner, PathFollower, PathDashboard` | Reuse A* and path follower nodes and HTML handler. |
| 17 | `def normalized_scan(msg):` | Define function that adapts incoming scan to expected 61 angular samples. |
| 18 | `"""Use the same angular samples as the lightweight controller; clamp invalid values."""` | Documentation says resample and limit invalid values. |
| 19 | `if not msg.ranges or msg.angle_increment <= 0:` | Reject empty scans or invalid angular increment. |
| 20 | `return []` | Return empty list to signal malformed data. |
| 21 | `result = []` | Start output scan. |
| 22 | `for angle in ANGLES:` | For each angle expected by the original controller... |
| 23 | `i = round((angle - msg.angle_min) / msg.angle_increment)` | Convert angle to nearest input ray index. |
| 24 | `if not 0 <= i < len(msg.ranges):` | Verify index is valid. |
| 25 | `return []` | Reject if any expected ray falls outside measurement array. |
| 26 | `r = msg.ranges[i]` | Read incoming range. |
| 27 | `result.append(MAX_RANGE if r == math.inf else (0.02 if not math.isfinite(r) else min(MAX_RANGE, max(0.02, r))))` | Positive infinity means no hit (use max range); other invalid values become 2 cm; finite values clamped to 2 cm–6 m. |
| 28 | `return result` | Return normalized scan. |
| 30 | `class GazeboMonitor(Node):` | Node that updates dashboard from actual Gazebo topics (via bridge). |
| 31 | `def __init__(self):` | Constructor. |
| 32 | `super().__init__("gazebo_dashboard_monitor")` | Initialize node name. |
| 33 | `self.create_subscription(LaserScan, "/scan", self.scan, qos_profile_sensor_data)` | Subscribe to LiDAR with sensor QoS. |
| 34 | `self.create_subscription(Odometry, "/odom", self.odom, 10)` | Subscribe to odometry. |
| 35 | `self.trail = []` | Start empty trail. |
| 36 | `self.has_scan = self.has_odom = False` | Initially no scans and no odometry. |
| 38 | `def scan(self, msg):` | Scan callback. |
| 39 | `ranges = normalized_scan(msg)` | Convert scan to expected angle set. |
| 40 | `if ranges:` | If valid... |
| 41 | `self.has_scan = True` | Remember scan received. |
| 42 | `with lock:` | Lock dashboard state. |
| 43 | `state.update(scan=ranges, waiting=not self.has_odom)` | Save ranges and whether still awaiting odometry. |
| 45 | `def odom(self, msg):` | Odometry callback. |
| 46 | `p,q = msg.pose.pose.position,msg.pose.pose.orientation` | Extract position and quaternion. |
| 47 | `theta = math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))` | Convert quaternion to heading yaw. |
| 48 | `self.trail = (self.trail + [[p.x,p.y]])[-1200:]` | Append latest position and keep 1,200 points. |
| 49 | `self.has_odom = True` | Remember odometry received. |
| 50 | `with lock:` | Lock shared dashboard state. |
| 51 | `state.update(pose=[p.x,p.y,theta],trail=self.trail.copy(),waiting=not self.has_scan)` | Save pose, trail and whether waiting for first scan. |
| 53 | `class GazeboAvoidance(Node):` | Define avoidance controller for Gazebo. |
| 54 | `"""Same reactive decision function, now receiving actual simulated LiDAR."""` | Reuses same decision algorithm, but sensor comes from Gazebo. |
| 55 | `def __init__(self):` | Constructor. |
| 56 | `super().__init__("obstacle_avoidance")` | Initialize node name obstacle_avoidance. |
| 57 | `self.turn = 0` | Start turn memory at zero. |
| 58 | `self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)` | Publish Twist velocity commands on /cmd_vel. |
| 59 | `self.create_subscription(LaserScan, "/scan", self.on_scan, qos_profile_sensor_data)` | Subscribe to /scan with sensor-data QoS. |
| 60 | `self.last_scan = None` | No scan received initially. |
| 61 | `self.create_timer(0.2, self.watchdog)` | A 0.2-second timer checks scan timeout. |
| 63 | `def watchdog(self):` | Watchdog callback. |
| 64 | `from time import monotonic` | Import elapsed-time clock. |
| 65 | `if self.last_scan is None or monotonic()-self.last_scan > 0.5:` | If no scan or scan older than 0.5 s... |
| 66 | `self.cmd_pub.publish(Twist())` | Publish an empty Twist (zero speeds). |
| 67 | `with lock:` | Protect state. |
| 68 | `state.update(v=0.0,w=0.0,mode="Waiting for scan")` | Display stopped/waiting mode. |
| 70 | `def on_scan(self,msg):` | Define scan callback. |
| 71 | `from time import monotonic` | Import elapsed-time clock. |
| 72 | `ranges = normalized_scan(msg)` | Resample/validate scan. |
| 73 | `if not ranges:` | Check whether invalid. |
| 74 | `return` | Skip bad scan. |
| 75 | `self.last_scan = monotonic()` | Mark time when valid scan arrived. |
| 76 | `v,w,self.turn,front=decide(ranges,self.turn)` | Use existing obstacle avoidance algorithm to obtain v, w, turn and front clearance. |
| 77 | `cmd=Twist()` | Construct Twist. |
| 78 | `cmd.linear.x,cmd.angular.z=v,w` | Fill velocity fields. |
| 79 | `self.cmd_pub.publish(cmd)` | Publish command to Gazebo via bridge. |
| 80 | `with lock:` | Lock state. |
| 81 | `state.update(front=front,v=v,w=w,mode="Turning" if self.turn else "Moving forward")` | Store current values/mode for dashboard. |
| 83 | `def main():` | Main application. |
| 84 | `parser=argparse.ArgumentParser()` | Create command-line argument parser. |
| 85 | `parser.add_argument("mode",choices=["avoid","plan"])` | Require mode to be avoid or plan. |
| 86 | `args=parser.parse_args()` | Parse argument. |
| 87 | `rclpy.init()` | Initialize ROS 2. |
| 88 | `with lock:` | Lock dashboard state. |
| 89 | `state.update(backend="Gazebo Jetty",waiting=True)` | Tell dashboard Gazebo is backend and initially waiting. |
| 90 | `monitor=GazeboMonitor()` | Create visualization monitor. |
| 91 | `if args.mode=="avoid":` | Choose avoidance mode when specified. |
| 92 | `nodes=[monitor,GazeboAvoidance()]` | Start monitor and reactive controller. |
| 93 | `dashboard=Dashboard` | Use standard avoidance dashboard. |
| 94 | `else:` | Otherwise choose plan mode. |
| 95 | `nodes=[monitor,GlobalPlanner(),PathFollower()]` | Start monitor, A* planner and path follower. |
| 96 | `dashboard=PathDashboard` | Use path dashboard. |
| 97 | `executor=SingleThreadedExecutor()` | Create executor. |
| 98 | `for n in nodes:` | Loop over chosen nodes. |
| 99 | `executor.add_node(n)` | Register each node. |
| 100 | `server=ThreadingHTTPServer(("0.0.0.0",8000),dashboard)` | Create HTTP server on port 8000. |
| 101 | `Thread(target=server.serve_forever,daemon=True).start()` | Serve in a background thread. |
| 102 | `print("Gazebo backend: open private port 8000. Waiting for bridged /scan and /odom.",flush=True)` | Print launch instructions. |
| 103 | `try:` | Begin protected execution. |
| 104 | `executor.spin()` | Run ROS callbacks. |
| 105 | `except KeyboardInterrupt:` | Catch Ctrl+C. |
| 106 | `pass` | Do nothing here, cleanup follows. |
| 107 | `finally:` | Always run cleanup. |
| 108 | `server.shutdown()` | Stop web server. |
| 109 | `server.server_close()` | Close socket. |
| 110 | `executor.shutdown()` | Stop executor. |
| 111 | `for n in nodes:` | Loop through nodes. |
| 112 | `n.destroy_node()` | Destroy each node. |
| 113 | `if rclpy.ok():` | If ROS context is active... |
| 114 | `rclpy.shutdown()` | Shut down context. |
| 116 | `if __name__=="__main__":` | If script is executed directly... |
| 117 | `main()` | Call main. |

</details>

<details>
<summary><strong>gazebo/lab.sdf — 41 nonblank lines explained</strong></summary>

Actual source line numbers from the repository at the time this guide was generated. Blank separator lines are omitted. Read left to right: what the code says, then what it means.

| Line | Source | Simple explanation |
|---:|---|---|
| 1 | `<?xml version="1.0"?>` | Declares XML document format. |
| 2 | `<sdf version="1.9">` | Opens Simulation Description Format (SDF), version 1.9. |
| 3 | `<world name="portfolio_lab">` | Starts world named portfolio_lab. |
| 4 | `<physics name="physics" type="ignored"><max_step_size>0.005</max_step_size><real_time_factor>1</real_time_factor></physics>` | Set simulation time step 5 ms, target real-time factor 1; ignored allows selected physics plugin engine. |
| 5 | `<plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>` | Load Gazebo physics system plugin. |
| 6 | `<plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>` | Load user-commands plugin for interacting with world entities. |
| 7 | `<plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>` | Load scene broadcaster so a visualization client can receive the scene. |
| 8 | `<plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>` | Load sensor system with OGRE2 renderer, needed for GPU LiDAR. |
| 9 | `<scene><ambient>0.65 0.65 0.65 1</ambient><background>0.98 0.96 0.97 1</background></scene>` | Set ambient light and soft pink/white background; color numbers are RGBA fractions. |
| 10 | `<light name="sun" type="directional"><pose>0 0 8 0 0 0</pose><diffuse>0.9 0.9 0.9 1</diffuse><direction>-0.4 0.2 -1</direction><cast_shadows>true</cast_shadows></light>` | Add directional sun light: position/rotation, color, direction and shadows. |
| 11 | `<model name="floor"><static>true</static><pose>4 2.5 -0.05 0 0 0</pose><link name="link"><collision name="collision"><geometry><box><size>8.3 5.3 0.1</size></box></geometry></collision><visual name="visual"><geometry><box><size>8.3 5.3 0.1</size></box></geometry><material><ambient>0.95 0.91 0.93 1</ambient><diffuse>0.95 0.91 0.93 1</diffuse></material></visual></link></model>` | Static floor: box dimensions, pose, physical collision shape and pastel visual appearance. |
| 12 | `<model name="west"><static>true</static><pose>-0.05 2.5 0.35 0 0 0</pose><link name="link"><collision name="collision"><geometry><box><size>0.1 5.2 0.7</size></box></geometry></collision><visual name="visual"><geometry><box><size>0.1 5.2 0.7</size></box></geometry><material><ambient>0.65 0.55 0.60 1</ambient><diffuse>0.65 0.55 0.60 1</diffuse></material></visual></link></model>` | Static west wall: position, collision/visual box dimensions and material. |
| 13 | `<model name="east"><static>true</static><pose>8.05 2.5 0.35 0 0 0</pose><link name="link"><collision name="collision"><geometry><box><size>0.1 5.2 0.7</size></box></geometry></collision><visual name="visual"><geometry><box><size>0.1 5.2 0.7</size></box></geometry><material><ambient>0.65 0.55 0.60 1</ambient><diffuse>0.65 0.55 0.60 1</diffuse></material></visual></link></model>` | Static east wall. |
| 14 | `<model name="south"><static>true</static><pose>4 -0.05 0.35 0 0 0</pose><link name="link"><collision name="collision"><geometry><box><size>8 0.1 0.7</size></box></geometry></collision><visual name="visual"><geometry><box><size>8 0.1 0.7</size></box></geometry><material><ambient>0.65 0.55 0.60 1</ambient><diffuse>0.65 0.55 0.60 1</diffuse></material></visual></link></model>` | Static south wall. |
| 15 | `<model name="north"><static>true</static><pose>4 5.05 0.35 0 0 0</pose><link name="link"><collision name="collision"><geometry><box><size>8 0.1 0.7</size></box></geometry></collision><visual name="visual"><geometry><box><size>8 0.1 0.7</size></box></geometry><material><ambient>0.65 0.55 0.60 1</ambient><diffuse>0.65 0.55 0.60 1</diffuse></material></visual></link></model>` | Static north wall. |
| 16 | `<model name="obstacle_1"><static>true</static><pose>3.1 2.5 0.35 0 0 0</pose><link name="link"><collision name="collision"><geometry><cylinder><radius>0.52</radius><length>0.7</length></cylinder></geometry></collision><visual name="visual"><geometry><cylinder><radius>0.52</radius><length>0.7</length></cylinder></geometry><material><ambient>0.65 0.55 0.60 1</ambient><diffuse>0.65 0.55 0.60 1</diffuse></material></visual></link></model>` | Static obstacle 1: cylinder radius 52 cm and height 70 cm, pose and material. |
| 17 | `<model name="obstacle_2"><static>true</static><pose>6.15 3.6 0.35 0 0 0</pose><link name="link"><collision name="collision"><geometry><cylinder><radius>0.58</radius><length>0.7</length></cylinder></geometry></collision><visual name="visual"><geometry><cylinder><radius>0.58</radius><length>0.7</length></cylinder></geometry><material><ambient>0.65 0.55 0.60 1</ambient><diffuse>0.65 0.55 0.60 1</diffuse></material></visual></link></model>` | Static obstacle 2: cylinder radius 58 cm and height 70 cm. |
| 18 | `<model name="obstacle_3"><static>true</static><pose>5.3 0.95 0.35 0 0 0</pose><link name="link"><collision name="collision"><geometry><cylinder><radius>0.4</radius><length>0.7</length></cylinder></geometry></collision><visual name="visual"><geometry><cylinder><radius>0.4</radius><length>0.7</length></cylinder></geometry><material><ambient>0.65 0.55 0.60 1</ambient><diffuse>0.65 0.55 0.60 1</diffuse></material></visual></link></model>` | Static obstacle 3: cylinder radius 40 cm and height 70 cm. |
| 19 | `<model name="rose_robot">` | Start moving robot model rose_robot. |
| 20 | `<pose>1 2.5 0.12 0 0 0</pose>` | Initial model pose (x,y,z,roll,pitch,yaw); z=12 cm lifts body off ground. |
| 21 | `<link name="base_link">` | Start main rigid body link called base_link. |
| 22 | `<inertial><mass>2</mass><inertia><ixx>0.016</ixx><iyy>0.016</iyy><izz>0.022</izz></inertia></inertial>` | Specify body mass of 2 kg and moments of inertia around each axis. |
| 23 | `<collision name="collision"><geometry><cylinder><radius>0.15</radius><length>0.12</length></cylinder></geometry></collision><visual name="visual"><geometry><cylinder><radius>0.15</radius><length>0.12</length></cylinder></geometry><material><ambient>0.906 0.651 0.722 1</ambient><diffuse>0.906 0.651 0.722 1</diffuse></material></visual>` | Describe circular collision shape and matching pink visual shape. |
| 24 | `<collision name="caster"><pose>-0.12 0 -0.09 0 0 0</pose><geometry><sphere><radius>0.03</radius></sphere></geometry><surface><friction><ode><mu>0.02</mu><mu2>0.02</mu2></ode></friction></surface></collision>` | Add rear spherical passive support contact, low friction. |
| 25 | `<visual name="caster_visual"><pose>-0.12 0 -0.09 0 0 0</pose><geometry><sphere><radius>0.03</radius></sphere></geometry><material><ambient>0.13 0.10 0.13 1</ambient><diffuse>0.13 0.10 0.13 1</diffuse></material></visual>` | Give support a visible dark sphere shape. |
| 26 | `<visual name="lidar_housing"><pose>0 0 0.085 0 0 0</pose><geometry><cylinder><radius>0.045</radius><length>0.04</length></cylinder></geometry><material><ambient>0.13 0.10 0.13 1</ambient><diffuse>0.13 0.10 0.13 1</diffuse></material></visual>` | Add dark cylinder as LiDAR housing; visual-only shape. |
| 27 | `<sensor name="lidar" type="gpu_lidar"><pose>0 0 0.13 0 0 0</pose><topic>/scan</topic><update_rate>10</update_rate><always_on>true</always_on><visualize>true</visualize><lidar><scan><horizontal><samples>61</samples><resolution>1</resolution><min_angle>-1.57079632679</min_angle><max_angle>1.57079632679</max_angle></horizontal></scan><range><min>0.02</min><max>6.0</max><resolution>0.01</resolution></range></lidar></sensor>` | GPU LiDAR: sensor pose, Gazebo topic /scan, 10 Hz, always enabled, 61 horizontal rays over ±90°, range 2 cm to 6 m, 1 cm range resolution. |
| 28 | `</link>` | End body link. |
| 29 | `<link name="left_wheel"><pose>0 0.16 -0.05 1.57079632679 0 0</pose><inertial><mass>0.2</mass><inertia><ixx>0.0003</ixx><iyy>0.0003</iyy><izz>0.00049</izz></inertia></inertial><collision name="collision"><geometry><cylinder><radius>0.07</radius><length>0.04</length></cylinder></geometry></collision><visual name="visual"><geometry><cylinder><radius>0.07</radius><length>0.04</length></cylinder></geometry><material><ambient>0.13 0.10 0.13 1</ambient><diffuse>0.13 0.10 0.13 1</diffuse></material></visual></link>` | Left wheel: offset, cylinder rotated about X, mass/inertia, physical/visual wheel shape radius 7 cm. |
| 30 | `<joint name="left_joint" type="revolute"><parent>base_link</parent><child>left_wheel</child><axis><xyz expressed_in="__model__">0 1 0</xyz><limit><lower>-1e16</lower><upper>1e16</upper></limit></axis></joint>` | Revolute joint connects body to left wheel, axis along model y; very wide angle limits allow many rotations. |
| 31 | `<link name="right_wheel"><pose>0 -0.16 -0.05 1.57079632679 0 0</pose><inertial><mass>0.2</mass><inertia><ixx>0.0003</ixx><iyy>0.0003</iyy><izz>0.00049</izz></inertia></inertial><collision name="collision"><geometry><cylinder><radius>0.07</radius><length>0.04</length></cylinder></geometry></collision><visual name="visual"><geometry><cylinder><radius>0.07</radius><length>0.04</length></cylinder></geometry><material><ambient>0.13 0.10 0.13 1</ambient><diffuse>0.13 0.10 0.13 1</diffuse></material></visual></link>` | Right wheel with same dimensions on opposite side. |
| 32 | `<joint name="right_joint" type="revolute"><parent>base_link</parent><child>right_wheel</child><axis><xyz expressed_in="__model__">0 1 0</xyz><limit><lower>-1e16</lower><upper>1e16</upper></limit></axis></joint>` | Joint connects right wheel to body and permits rotation around model y. |
| 33 | `<plugin filename="gz-sim-diff-drive-system" name="gz::sim::systems::DiffDrive">` | Begin Differential Drive system plugin. |
| 34 | `<left_joint>left_joint</left_joint><right_joint>right_joint</right_joint><wheel_separation>0.32</wheel_separation><wheel_radius>0.07</wheel_radius><topic>/cmd_vel</topic><odom_topic>/wheel_odom</odom_topic><odom_publish_frequency>20</odom_publish_frequency>` | Name left/right wheel joints, 32 cm separation, 7 cm wheel radius; receive /cmd_vel and publish wheel odometry /wheel_odom at 20 Hz. |
| 35 | `</plugin>` | End differential-drive plugin. |
| 36 | `<plugin filename="gz-sim-odometry-publisher-system" name="gz::sim::systems::OdometryPublisher">` | Start simulator ground-truth pose odometry publisher plugin. |
| 37 | `<odom_topic>/odom</odom_topic><odom_frame>map</odom_frame><robot_base_frame>base_link</robot_base_frame><odom_publish_frequency>20</odom_publish_frequency><dimensions>2</dimensions>` | Publish /odom in map frame relative to base_link, 20 Hz, planar 2D. This is simulator-provided pose, not noisy encoder-based estimation. |
| 38 | `</plugin>` | End odometry plugin. |
| 39 | `</model>` | End robot model. |
| 40 | `</world>` | End simulation world. |
| 41 | `</sdf>` | End SDF document. |

</details>

## 8. Explain it in the interview

**After running and understanding the demo**, you could explain:

> I use A* to calculate a route on an inflated, known static map. The planner publishes a `nav_msgs/Path` on `/plan`. The path follower receives the route and robot pose on `/odom`, calculates heading error, and sends forward and angular velocity on `/cmd_vel`. It stops at the destination. This is not Nav2 or SLAM.

> I use ROS 2 Lyrical in a remote Linux container in GitHub Codespaces, accessed from my Windows laptop. I prepared this project with AI assistance to refresh and practice my ROS 2 skills.

Be precise: the pure Python tests passed during development; actual ROS 2 execution must be checked in your Codespace, especially the optional Gazebo backend. Don't claim physical hardware, industrial validation or capabilities this example does not implement.

[Return to repository README](../README.md)
