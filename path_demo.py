"""Three ROS 2 nodes: odometry simulation, A* global planner, waypoint controller."""
import math
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
from rclpy.qos import QoSProfile, DurabilityPolicy
from geometry_msgs.msg import Twist, PoseStamped
from nav_msgs.msg import Path as RosPath, Odometry
from demo import Simulator, Dashboard, state, lock
from path_planning import START, GOAL, astar, track, distance

class OdomSimulator(Simulator):
    def __init__(self):
        super().__init__()
        self.odom_pub=self.create_publisher(Odometry,"/odom",10)
    def tick(self):
        super().tick()
        x,y,theta=self.pose
        msg=Odometry()
        msg.header.stamp=self.get_clock().now().to_msg()
        msg.header.frame_id="map"
        msg.child_frame_id="base_link"
        msg.pose.pose.position.x=x
        msg.pose.pose.position.y=y
        msg.pose.pose.orientation.z=math.sin(theta/2)
        msg.pose.pose.orientation.w=math.cos(theta/2)
        msg.twist.twist.linear.x=self.v
        msg.twist.twist.angular.z=self.w
        self.odom_pub.publish(msg)

PLAN_QOS=QoSProfile(depth=1,durability=DurabilityPolicy.TRANSIENT_LOCAL)

class GlobalPlanner(Node):
    def __init__(self):
        super().__init__("astar_planner")
        self.pub=self.create_publisher(RosPath,"/plan",PLAN_QOS)
        self.route=astar(START,GOAL)
        self.timer=self.create_timer(0.5,self.publish_plan)
        with lock:
            state.update(path=self.route, goal=GOAL, remaining=distance(START,GOAL))
    def publish_plan(self):
        msg=RosPath()
        msg.header.frame_id="map"
        msg.header.stamp=self.get_clock().now().to_msg()
        for x,y in self.route:
            p=PoseStamped()
            p.header=msg.header
            p.pose.position.x=x
            p.pose.position.y=y
            p.pose.orientation.w=1.0
            msg.poses.append(p)
        self.pub.publish(msg)
        self.get_logger().info(f"Planned {len(self.route)} waypoints")
        self.timer.cancel()

class PathFollower(Node):
    def __init__(self):
        super().__init__("path_follower")
        self.route=[]
        self.index=0
        self.cmd_pub=self.create_publisher(Twist,"/cmd_vel",10)
        self.create_subscription(RosPath,"/plan",self.on_plan,PLAN_QOS)
        self.create_subscription(Odometry,"/odom",self.on_odom,10)
    def on_plan(self,msg):
        self.route=[(p.pose.position.x,p.pose.position.y) for p in msg.poses]
        self.index=1
    def on_odom(self,msg):
        if not self.route: return
        p,q=msg.pose.pose.position,msg.pose.pose.orientation
        theta=math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
        v,w,self.index=track((p.x,p.y,theta),self.route,self.index)
        cmd=Twist()
        cmd.linear.x,cmd.angular.z=v,w
        self.cmd_pub.publish(cmd)
        reached=self.index>=len(self.route)
        with lock:
            state.update(v=v,w=w,remaining=distance((p.x,p.y),GOAL),
                         mode="Goal reached" if reached else "Tracking path")

class PathDashboard(Dashboard):
    def do_GET(self):
        if self.path!="/":
            return super().do_GET()
        data=Path(__file__).with_name("path_dashboard.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(data)

def main():
    rclpy.init()
    sim,planner,follower=OdomSimulator(),GlobalPlanner(),PathFollower()
    executor=SingleThreadedExecutor()
    for node in (sim,planner,follower): executor.add_node(node)
    server=ThreadingHTTPServer(("0.0.0.0",8000),PathDashboard)
    Thread(target=server.serve_forever,daemon=True).start()
    print("A* path planning demo: open private port 8000.",flush=True)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        executor.shutdown()
        for node in (sim,planner,follower): node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()

if __name__=="__main__": main()
