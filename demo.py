"""Start two real ROS 2 nodes and a tiny web visualization."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread, Lock
from time import monotonic
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
import rclpy
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from model import ANGLES, MAX_RANGE, OBSTACLES, WIDTH, HEIGHT, decide, scan_distances, step_pose

state = {"pose":[1.0,2.5,0.0],"scan":[],"front":None,"v":0,"w":0,"mode":"Waiting","trail":[],"distro":os.environ.get("ROS_DISTRO","unknown")}
lock = Lock()

class Simulator(Node):
    def __init__(self):
        super().__init__("simulated_robot")
        self.pose = (1., 2.5, 0.)
        self.v = self.w = 0.
        self.last = 0.
        self.scan_pub = self.create_publisher(LaserScan, "/scan", 10)
        self.create_subscription(Twist, "/cmd_vel", self.on_cmd, 10)
        self.create_timer(0.1, self.tick)
        self.trail = []

    def on_cmd(self, msg):
        self.v, self.w = msg.linear.x, msg.angular.z
        self.last = monotonic()

    def tick(self):
        if monotonic()-self.last > 0.5:
            self.v = self.w = 0.
        self.pose = step_pose(self.pose, self.v, self.w, 0.1)
        x,y,theta = self.pose
        ranges = scan_distances(x,y,theta)
        msg = LaserScan()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "base_laser"
        msg.angle_min, msg.angle_max = ANGLES[0], ANGLES[-1]
        msg.angle_increment = ANGLES[1]-ANGLES[0]
        msg.range_min, msg.range_max = 0.02, MAX_RANGE
        msg.scan_time = 0.1
        msg.ranges = ranges
        self.scan_pub.publish(msg)
        self.trail = (self.trail+[[x,y]])[-600:]
        with lock:
            state.update(pose=list(self.pose), scan=ranges, trail=self.trail.copy())

class ObstacleAvoidance(Node):
    def __init__(self):
        super().__init__("obstacle_avoidance")
        self.turn = 0
        self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.create_subscription(LaserScan, "/scan", self.on_scan, 10)

    def on_scan(self, msg):
        v,w,self.turn,front = decide(msg.ranges,self.turn)
        cmd = Twist()
        cmd.linear.x, cmd.angular.z = v,w
        self.cmd_pub.publish(cmd)
        with lock:
            state.update(front=front,v=v,w=w,mode="Turning" if self.turn else "Moving forward")

class Dashboard(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/state":
            with lock:
                data = json.dumps({**state,"obstacles":OBSTACLES,"size":[WIDTH,HEIGHT],"angles":ANGLES}).encode()
            typ = "application/json"
        elif self.path == "/":
            data = Path(__file__).with_name("dashboard.html").read_bytes()
            typ = "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type",typ)
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(data)
    def log_message(self,*args):
        pass

def main():
    rclpy.init()
    sim = Simulator()
    controller = ObstacleAvoidance()
    executor = SingleThreadedExecutor()
    executor.add_node(sim)
    executor.add_node(controller)
    server = ThreadingHTTPServer(("0.0.0.0",8000),Dashboard)
    Thread(target=server.serve_forever,daemon=True).start()
    print("Open port 8000 (private) for the live robot demo.",flush=True)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        executor.shutdown()
        sim.destroy_node()
        controller.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    main()
