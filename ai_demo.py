"""Embodied-AI-inspired ROS 2 demo: learned LiDAR-to-action policy."""
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from demo import Simulator, Dashboard, state, lock
from learned_policy import features, train_policy, ACTIONS

class LearnedController(Node):
    def __init__(self, tree):
        super().__init__("learned_policy")
        self.tree = tree
        self.previous = 0
        self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.create_subscription(LaserScan, "/scan", self.on_scan, 10)

    def on_scan(self, msg):
        if len(msg.ranges) != 61:
            return
        x = features(msg.ranges, self.previous)
        self.previous = self.tree.predict(x)
        v, w, action = ACTIONS[self.previous]
        cmd = Twist()
        cmd.linear.x, cmd.angular.z = v, w
        self.cmd_pub.publish(cmd)
        with lock:
            state.update(front=x[0], v=v, w=w, mode=action)

class AIDashboard(Dashboard):
    def do_GET(self):
        if self.path != "/":
            return super().do_GET()
        data = Path(__file__).with_name("ai_dashboard.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

def main():
    tree, accuracy, n_train, n_test = train_policy()
    print(f"Trained on {n_train} demonstrations. Expert agreement on {n_test} separate scans: {accuracy:.1%}")
    rclpy.init()
    with lock:
        state.update(accuracy=accuracy, n_train=n_train, n_test=n_test)
    sim, controller = Simulator(), LearnedController(tree)
    executor = SingleThreadedExecutor()
    executor.add_node(sim)
    executor.add_node(controller)
    server = ThreadingHTTPServer(("0.0.0.0", 8000), AIDashboard)
    Thread(target=server.serve_forever, daemon=True).start()
    print("Open private port 8000 for the learned policy demo.", flush=True)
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
