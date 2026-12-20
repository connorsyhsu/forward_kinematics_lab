# Source this (don't run it) in every laptop terminal that should talk ROS for this lab:
#
#   source ros_env.sh                       # simulation: ROS stays on this laptop
#   PUPPER_IP=10.0.0.42 source ros_env.sh   # real robot: talk to the Pupper at that IP
#
# It activates the conda env with ROS 2 + RViz2 and the workspace with pupper_v3_description.
# Override with CONDA_ENV / PUPPER_WS. With PUPPER_IP set, ROS_DOMAIN_ID must match the Pupper's
# (default 0); use your group number on both sides so you don't see other groups' robots.

CONDA_ENV="${CONDA_ENV:-ros2_jazzy}"
PUPPER_WS="${PUPPER_WS:-$HOME/pupperv3-monorepo/ros2_ws}"

CONDA_BASE="$(conda info --base 2>/dev/null || echo "$HOME/miniforge3")"
source "$CONDA_BASE/etc/profile.d/conda.sh"
conda activate "$CONDA_ENV" || return 1

if [ ! -f "$PUPPER_WS/install/local_setup.sh" ]; then
  echo "pupper_v3_description not found: build it in $PUPPER_WS or set PUPPER_WS" >&2
  return 1
fi
if [ -n "$ZSH_VERSION" ]; then
  source "$PUPPER_WS/install/local_setup.zsh"
else
  source "$PUPPER_WS/install/local_setup.bash"
fi

unset ROS_LOCALHOST_ONLY
if [ -n "$PUPPER_IP" ]; then
  # Real robot: find the Pupper by its IP directly (works where WiFi blocks multicast).
  export ROS_AUTOMATIC_DISCOVERY_RANGE=SUBNET
  export ROS_STATIC_PEERS="$PUPPER_IP"
  export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-0}"
  echo "ROS: talking to Pupper at $PUPPER_IP (ROS_DOMAIN_ID=$ROS_DOMAIN_ID)"
else
  # Simulation: keep ROS traffic on this laptop.
  export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
  unset ROS_STATIC_PEERS
fi
