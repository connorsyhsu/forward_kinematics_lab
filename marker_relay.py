"""Bundle the per-leg spheres from /marker into one MarkerArray on /marker_array.

forward_kinematics.py publishes the four legs as four separate Marker messages. RViz on a
laptop (software rendering) drops some of them under load, so random legs only update every
few seconds. This relay keeps the latest marker of each leg and republishes all four together
at a fixed rate, so RViz either gets every leg or none. Used by sim.launch.py with sim.rviz.
"""

import rclpy
from rclpy.node import Node
from builtin_interfaces.msg import Time
from visualization_msgs.msg import Marker, MarkerArray


class MarkerRelay(Node):
    def __init__(self):
        super().__init__("marker_relay")
        self.latest = {}  # (ns, id) -> Marker
        self.create_subscription(Marker, "marker", self.on_marker, 100)
        self.publisher = self.create_publisher(MarkerArray, "marker_array", 10)
        self.create_timer(1.0 / 30.0, self.publish)  # RViz draws at 30 fps

    def on_marker(self, msg):
        # Stamp 0 = "use the latest transform", so RViz never waits on TF for these.
        msg.header.stamp = Time()
        self.latest[(msg.ns, msg.id)] = msg

    def publish(self):
        if self.latest:
            self.publisher.publish(MarkerArray(markers=list(self.latest.values())))


def main():
    rclpy.init()
    node = MarkerRelay()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
