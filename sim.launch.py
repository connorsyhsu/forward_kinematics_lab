"""Run the forward kinematics lab on a laptop, without the robot.

Starts robot_state_publisher (Pupper URDF), fake_joint_states.py (moves the legs),
forward_kinematics.py (your FK -> /marker), marker_relay.py (/marker -> /marker_array)
and RViz2 with sim.rviz.

    ros2 launch sim.launch.py                  # all joints sweep
    ros2 launch sim.launch.py mode:=one        # one joint at a time
    ros2 launch sim.launch.py speed:=0.5       # slower
    ros2 launch sim.launch.py fk:=false        # run forward_kinematics.py yourself in another terminal
    ros2 launch sim.launch.py robot:=true      # real Pupper: its /joint_states, TF and robot model

Needs pupper_v3_description on the ROS path (source its workspace first; run_sim.sh does it).
"""

import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    lab_dir = os.path.dirname(os.path.abspath(__file__))

    robot_description = ParameterValue(
        Command(
            [
                PathJoinSubstitution([FindExecutable(name="xacro")]),
                " ",
                PathJoinSubstitution(
                    [FindPackageShare("pupper_v3_description"), "description", "pupper_v3.urdf.xacro"]
                ),
            ]
        ),
        value_type=str,
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("mode", default_value="all", description="all | one"),
            DeclareLaunchArgument("speed", default_value="1.0", description="Leg motion speed multiplier"),
            DeclareLaunchArgument("fk", default_value="true", description="Also start forward_kinematics.py"),
            DeclareLaunchArgument(
                "robot",
                default_value="false",
                description="Use the real Pupper's /joint_states and TF instead of the fake legs",
            ),
            Node(
                package="robot_state_publisher",
                executable="robot_state_publisher",
                parameters=[{"robot_description": robot_description}],
                output="both",
                condition=UnlessCondition(LaunchConfiguration("robot")),
            ),
            ExecuteProcess(
                cmd=[
                    "python3",
                    os.path.join(lab_dir, "fake_joint_states.py"),
                    "--mode",
                    LaunchConfiguration("mode"),
                    "--speed",
                    LaunchConfiguration("speed"),
                ],
                cwd=lab_dir,
                output="both",
                condition=UnlessCondition(LaunchConfiguration("robot")),
            ),
            ExecuteProcess(
                cmd=["python3", os.path.join(lab_dir, "forward_kinematics.py")],
                cwd=lab_dir,
                output="both",
                condition=IfCondition(LaunchConfiguration("fk")),
            ),
            # Bundles the four /marker spheres into one /marker_array message, so RViz can't
            # drop single legs when it falls behind (see marker_relay.py).
            ExecuteProcess(
                cmd=["python3", os.path.join(lab_dir, "marker_relay.py")],
                cwd=lab_dir,
                output="both",
            ),
            Node(
                package="rviz2",
                executable="rviz2",
                arguments=["-d", os.path.join(lab_dir, "sim.rviz")],
                output="both",
            ),
        ]
    )
