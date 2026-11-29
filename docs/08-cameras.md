# 8. Cameras

Cameras are not needed for the follow-me demo. They become necessary as soon as you record data for training, because the camera images are what a policy learns from.

This chapter adds three USB cameras, gives them stable names, and shows them live during teleoperation.

## Recommended setup

| Camera | Name used in this guide | Position |
| --- | --- | --- |
| Wrist camera | `wrist` | Mounted on the follower's gripper, looking at the jaws |
| Top camera | `top` | Fixed above and in front of the workspace, tilted towards the arm |
| Side camera | `side` | Fixed level with the table, to one side |

A wrist camera plus one fixed camera is the common minimum for the SO-101. The third camera shows height, which the other two judge poorly. [Chapter 11](11-task-kit.md) gives the exact positions for the training task.

Any UVC webcam works. This guide was planned with the 720p USB camera that Seeed Studio sells for the SO-101 (100° field of view, MJPEG at 30 frames per second). The hardware repository has printable [wrist and overhead camera mounts](https://github.com/TheRobotStudio/SO-ARM100#optional-hardware), including mounts for the 32 × 32 mm camera modules.

!!! note "No depth camera needed"
    LeRobot supports Intel RealSense depth cameras, but none of the policies in LeRobot 0.7 uses the depth image. A RealSense only pays off for later experiments; better light and rigid mounts improve training more.

## Connect the cameras

Three cameras at 30 frames per second are near the limit of what one USB controller can carry.

- Plug the cameras into **different USB-C ports** of the Spark, or into a powered hub per camera pair. Two cameras on one unpowered hub often fail to deliver 30 frames per second.
- Always request **MJPEG** (`fourcc: MJPG`). Uncompressed video at 640 × 480 and 30 frames per second takes most of a USB 2.0 link per camera.
- Keep the arm controller boards on a different port from the cameras, so that a camera problem cannot interrupt the servo bus.

## Find the cameras

```bash
source ~/so101-guide/env.sh
lerobot-find-cameras opencv
```

The tool lists every camera with its `Id` and default resolution, and saves one test image per camera to `outputs/captured_images/`. Open the images to see which ID is which camera.

## Give each camera a stable name

The numeric IDs (`/dev/video0`, `/dev/video2`, …) depend on the order in which the cameras were found, and can change after a reboot. Cameras of the same model also have identical serial numbers, so `/dev/v4l/by-id/` cannot tell them apart. Use the **USB port path** instead:

```bash
ls -l /dev/v4l/by-path/
```

Each camera shows up with several entries; use the one ending in `video-index0`. Unplug one camera, list again, and the missing line belongs to that camera. Write the three paths into `~/so101-guide/env.local.sh`:

```bash
export WRIST_CAM=/dev/v4l/by-path/platform-…-usb-0:1.1:1.0-video-index0
export TOP_CAM=/dev/v4l/by-path/platform-…-usb-0:1.2:1.0-video-index0
export SIDE_CAM=/dev/v4l/by-path/platform-…-usb-0:2:1.0-video-index0
```

The path names the physical port, so each camera must stay in its port from now on. Label the cables.

`env.sh` builds the variable `CAMERAS` from these three paths, with 640 × 480, 30 frames per second and MJPEG. Every recording, training and rollout command in this guide passes `--robot.cameras="$CAMERAS"`, so all of them use the same camera set. Check it:

```bash
source ~/so101-guide/env.sh
echo "$CAMERAS"
```

## Teleoperate with live camera view

This needs a desktop session on the Spark, because the Rerun viewer opens a window.

```bash
lerobot-teleoperate \
    --robot.type=so101_follower \
    --robot.port=$FOLLOWER_PORT \
    --robot.id=$FOLLOWER_ID \
    --robot.cameras="$CAMERAS" \
    --teleop.type=so101_leader \
    --teleop.port=$LEADER_PORT \
    --teleop.id=$LEADER_ID \
    --fps=30 \
    --display_data=true
```

The viewer shows the three camera images and the six joint values while you move the leader. `--fps=30` matches the camera rate; recording uses 30 as well.

If the command stops with a camera error, the camera probably does not support the requested resolution or frame rate. Use the values that `lerobot-find-cameras` listed for it, and change `CAM_WIDTH`, `CAM_HEIGHT` or `CAM_FPS` in `env.local.sh`.

## Run a soak test

Some DGX Spark units have shown USB dropouts under sustained camera load, where every device on the affected controller disconnects at once, including an arm board. NVIDIA reported a fix in a system update in 2026. Before you rely on the setup for long recording sessions:

1. Install all pending system updates and reboot.
2. Run the teleoperation command above for 30 minutes with all three cameras and both arms, moving the arm now and then.
3. Afterwards check the kernel log for USB resets:

```bash
sudo dmesg | grep -iE "usb.*(reset|disconnect)|uvcvideo"
```

No disconnect lines, and the viewer kept updating at the full rate: the setup is ready for recording.

## Placement rules that decide training quality

- **Light the scene evenly.** Avoid direct sunlight, reflections and moving shadows.
- **Fix the cameras rigidly.** Do not move them between recording sessions or between recording and running the policy.
- **Frame the task.** Object, gripper and target must be visible in at least one camera. Test: could you do the task by looking only at the camera images?
- **Keep the resolution modest.** 640 × 480 at 30 frames per second is enough: the policies shrink the images to 224 to 512 pixels anyway, and higher resolutions only slow down recording and training.

## Checklist

- [ ] All three cameras listed by `lerobot-find-cameras opencv`
- [ ] Stable `by-path` names written into `env.local.sh`, cables labelled
- [ ] `echo "$CAMERAS"` shows three cameras with your paths
- [ ] Live view shows all three images during teleoperation
- [ ] 30-minute soak test without USB disconnects
- [ ] Cameras fixed in their final position
