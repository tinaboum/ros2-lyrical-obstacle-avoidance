"""Optional Gazebo backend: the ROS controller stays in Python; physics runs in Gazebo."""
import argparse
import math
from http.server import ThreadingHTTPServer
from threading import Thread
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
from demo import Dashboard, state, lock
from model import ANGLES, MAX_RANGE, decide
from path_demo import GlobalPlanner, PathFollower, PathDashboard

def normalized_scan(msg):
    """Use the same angular samples as the lightweight controller; clamp invalid values."""
    if not msg.ranges or msg.angle_increment <= 0:
        return []
    result = []
    for angle in ANGLES:
        i = round((angle - msg.angle_min) / msg.angle_increment)
        if not 0 <= i < len(msg.ranges):
            return []
        r = msg.ranges[i]
        result.append(MAX_RANGE if r == math.inf else (0.02 if not math.isfinite(r) else min(MAX_RANGE, max(0.02, r))))
    return result

class GazeboMonitor(Node):
    def __init__(self):
        super().__init__("gazebo_dashboard_monitor")
        self.create_subscription(LaserScan, "/scan", self.scan, qos_profile_sensor_data)
        self.create_subscription(Odometry, "/odom", self.odom, 10)
        self.trail = []
        self.has_scan = self.has_odom = False

    def scan(self, msg):
        ranges = normalized_scan(msg)
        if ranges:
            self.has_scan = True
            with lock:
                state.update(scan=ranges, waiting=not self.has_odom)

    def odom(self, msg):
        p,q = msg.pose.pose.position,msg.pose.pose.orientation
        theta = math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
        self.trail = (self.trail + [[p.x,p.y]])[-1200:]
        self.has_odom = True
        with lock:
            state.update(pose=[p.x,p.y,theta],trail=self.trail.copy(),waiting=not self.has_scan)

class GazeboAvoidance(Node):
    """Same reactive decision function, now receiving actual simulated LiDAR."""
    def __init__(self):
        super().__init__("obstacle_avoidance")
        self.turn = 0
        self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.create_subscription(LaserScan, "/scan", self.on_scan, qos_profile_sensor_data)
        self.last_scan = None
        self.create_timer(0.2, self.watchdog)

    def watchdog(self):
        from time import monotonic
        if self.last_scan is None or monotonic()-self.last_scan > 0.5:
            self.cmd_pub.publish(Twist())
            with lock:
                state.update(v=0.0,w=0.0,mode="Waiting for scan")

    def on_scan(self,msg):
        from time import monotonic
        ranges = normalized_scan(msg)
        if not ranges:
            return
        self.last_scan = monotonic()
        v,w,self.turn,front=decide(ranges,self.turn)
        cmd=Twist()
        cmd.linear.x,cmd.angular.z=v,w
        self.cmd_pub.publish(cmd)
        with lock:
            state.update(front=front,v=v,w=w,mode="Turning" if self.turn else "Moving forward")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=["avoid","plan"])
    args=parser.parse_args()
    rclpy.init()
    with lock:
        state.update(backend="Gazebo Jetty",waiting=True)
    monitor=GazeboMonitor()
    if args.mode=="avoid":
        nodes=[monitor,GazeboAvoidance()]
        dashboard=Dashboard
    else:
        nodes=[monitor,GlobalPlanner(),PathFollower()]
        dashboard=PathDashboard
    executor=SingleThreadedExecutor()
    for n in nodes:
        executor.add_node(n)
    server=ThreadingHTTPServer(("0.0.0.0",8000),dashboard)
    Thread(target=server.serve_forever,daemon=True).start()
    print("Gazebo backend: open private port 8000. Waiting for bridged /scan and /odom.",flush=True)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        executor.shutdown()
        for n in nodes:
            n.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__=="__main__":
    main()
