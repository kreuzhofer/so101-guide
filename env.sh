# Settings for the SO-101 arms. Load it in every new terminal (bash):
#
#     source ~/so101-guide/env.sh
#
# It activates the Python environment in this folder and sets the four
# variables that every command in the guide uses. To change a value on one
# machine only, put the export line into env.local.sh next to this file;
# that file is loaded last and is not tracked by git.

SO101_HOME="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export SO101_HOME

if [ -f "$SO101_HOME/.venv/bin/activate" ]; then
  source "$SO101_HOME/.venv/bin/activate"
else
  echo "No Python environment in $SO101_HOME/.venv yet. Create it as described in chapter 2." >&2
fi

# Fixed device names, created by the udev rules in chapter 3.
export FOLLOWER_PORT=/dev/so101_follower
export LEADER_PORT=/dev/so101_leader

# Names under which LeRobot stores each arm's calibration. Keep them unchanged.
export FOLLOWER_ID=follower_01
export LEADER_ID=leader_01

# Cameras (chapter 8). Set the three paths in env.local.sh to the stable
# /dev/v4l/by-path/... names of your cameras; the numbers below are only placeholders.
export WRIST_CAM=/dev/video0
export TOP_CAM=/dev/video2
export SIDE_CAM=/dev/video4
export CAM_WIDTH=640
export CAM_HEIGHT=480
export CAM_FPS=30

if [ -f "$SO101_HOME/env.local.sh" ]; then
  source "$SO101_HOME/env.local.sh"
fi

# Camera set used by recording, training and rollout. Built after env.local.sh so
# that local camera paths are picked up. Remove a camera here and in every dataset
# consistently, or not at all.
so101_cam() {
  printf '%s: {type: opencv, index_or_path: "%s", width: %s, height: %s, fps: %s, fourcc: MJPG}' \
    "$1" "$2" "$CAM_WIDTH" "$CAM_HEIGHT" "$CAM_FPS"
}
CAMERAS="{ $(so101_cam wrist "$WRIST_CAM"), $(so101_cam top "$TOP_CAM"), $(so101_cam side "$SIDE_CAM") }"
export CAMERAS
unset -f so101_cam
