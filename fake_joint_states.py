"""Publish moving /joint_states for all 12 Pupper joints, so the lab can run on a laptop
without the robot (no ros2_control hardware needed).

Every joint swings smoothly within its URDF limits, each leg with its own phase, so you can
watch the robot model move in RViz and check that the end-effector markers from
forward_kinematics.py stay on the feet.

    python3 fake_joint_states.py                 # all joints sweep together (default)
    python3 fake_joint_states.py --mode one      # one joint at a time, easier to debug a single transform
    python3 fake_joint_states.py --speed 0.5     # slower
"""

import argparse
import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

LEGS = ["front_r", "front_l", "back_r", "back_l"]

# Joint limits (lower, upper) from pupper_v3.urdf.xacro. Right legs mirror left legs.
LIMITS = {
    "r": [(-1.22, 2.51), (-0.42, 3.14), (-2.79, 0.71)],
    "l": [(-2.51, 1.22), (-3.14, 0.42), (-0.71, 2.79)],
}

# How far each joint swings from zero (rad), before clipping to the limits above.
AMPLITUDE = [0.5, 1.0, 1.2]

# Phase offset for each leg so the legs don't all move in lockstep.
LEG_PHASE = {"front_r": 0.0, "front_l": math.pi, "back_r": math.pi, "back_l": 0.0}


def clip(value, low, high):
    return max(low, min(high, value))


class FakeJointStates(Node):
    def __init__(self, mode, speed):
        super().__init__("fake_joint_states")
        self.mode = mode
        self.speed = speed
        self.names = [f"leg_{leg}_{i}" for leg in LEGS for i in (1, 2, 3)]
        self.publisher = self.create_publisher(JointState, "joint_states", 10)
        self.start = self.get_clock().now()
        self.create_timer(0.02, self.tick)  # 50 Hz
        self.last_active = None
        self.get_logger().info(f"Publishing fake /joint_states (mode={mode}, speed={speed})")

    def joint_angle(self, leg, joint_index, t):
        low, high = LIMITS[leg[-1]][joint_index]
        amp = AMPLITUDE[joint_index]
        if self.mode == "all":
            phase = LEG_PHASE[leg] + joint_index * math.pi / 3
            return clip(amp * math.sin(2 * math.pi * 0.25 * t + phase), low, high)

        # "one": move a single joint at a time for 4 s each, cycling through all 12.
        period = 4.0
        active = int(t // period) % len(self.names)
        if self.names[active] != f"leg_{leg}_{joint_index + 1}":
            return 0.0
        return clip(amp * math.sin(2 * math.pi * (t % period) / period), low, high)

    def tick(self):
        t = (self.get_clock().now() - self.start).nanoseconds * 1e-9 * self.speed

        if self.mode == "one":
            active = self.names[int(t // 4.0) % len(self.names)]
            if active != self.last_active:
                self.get_logger().info(f"Moving {active}")
                self.last_active = active

        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = self.names
        msg.position = [self.joint_angle(leg, i, t) for leg in LEGS for i in range(3)]
        self.publisher.publish(msg)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mode", choices=["all", "one"], default="all")
    parser.add_argument("--speed", type=float, default=1.0)
    args, ros_args = parser.parse_known_args()

    rclpy.init(args=ros_args)
    node = FakeJointStates(args.mode, args.speed)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
