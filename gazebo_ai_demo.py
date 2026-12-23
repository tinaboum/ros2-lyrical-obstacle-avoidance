"""Run the learned policy against Gazebo LiDAR and robot physics, instead of the 2D model."""
from http.server import ThreadingHTTPServer
from threading import Thread
from time import monotonic
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from demo import state, lock
from ai_demo import AIDashboard
from gazebo_demo import GazeboMonitor, normalized_scan
from learned_policy import train_policy, features, ACTIONS

class GazeboLearnedController(Node):
    def __init__(self, tree):
        super().__init__("learned_policy")
        self.tree = tree
        self.previous = 0
        self.last_scan = None
        self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.create_subscription(LaserScan, "/scan", self.on_scan, qos_profile_sensor_data)
        self.create_timer(0.2, self.watchdog)

    def watchdog(self):
        if self.last_scan is None or monotonic() - self.last_scan > 0.5:
            self.cmd_pub.publish(Twist())
            with lock:
                state.update(v=0.0, w=0.0, mode="Waiting for scan")

    def on_scan(self, msg):
        scan = normalized_scan(msg)
        if not scan:
            return
        self.last_scan = monotonic()
        x = features(scan, self.previous)
        self.previous = self.tree.predict(x)
        v, w, action = ACTIONS[self.previous]
        command = Twist()
        command.linear.x, command.angular.z = v, w
        self.cmd_pub.publish(command)
        with lock:
            state.update(front=x[0], v=v, w=w, mode=action)

def main():
    tree, accuracy, n_train, n_test = train_policy()
    rclpy.init()
    with lock:
        state.update(accuracy=accuracy, n_train=n_train, n_test=n_test,
                     backend="Gazebo Jetty", waiting=True)
    monitor, controller = GazeboMonitor(), GazeboLearnedController(tree)
    executor = SingleThreadedExecutor()
    for node in (monitor, controller):
        executor.add_node(node)
    server = ThreadingHTTPServer(("0.0.0.0", 8000), AIDashboard)
    Thread(target=server.serve_forever, daemon=True).start()
    print("Gazebo learned-policy simulation. Training data is still from the lightweight model.", flush=True)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        executor.shutdown()
        for node in (monitor, controller):
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    main()
