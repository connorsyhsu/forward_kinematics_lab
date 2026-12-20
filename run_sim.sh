#!/usr/bin/env bash
# Run the FK lab viewer on a laptop in RViz2.
#
#   ./run_sim.sh                              # simulation: fake legs sweep
#   ./run_sim.sh mode:=one                    # simulation: one joint at a time
#   ./run_sim.sh speed:=0.5                   # simulation: slower
#   PUPPER_IP=10.0.0.42 ./run_sim.sh          # real robot: show the Pupper's actual joints
#
# Add fk:=false to run forward_kinematics.py yourself in another terminal
# (there: source ros_env.sh, with the same PUPPER_IP, then python3 forward_kinematics.py).
# See ros_env.sh for CONDA_ENV, PUPPER_WS and ROS_DOMAIN_ID.
set -e

LAB_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$LAB_DIR/ros_env.sh"

if [ -n "$PUPPER_IP" ]; then
  exec ros2 launch "$LAB_DIR/sim.launch.py" robot:=true "$@"
fi
exec ros2 launch "$LAB_DIR/sim.launch.py" "$@"
