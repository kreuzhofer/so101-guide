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

Any UVC webcam works. This guide uses three bare **32 × 32 mm USB camera modules** of the type the official SO-101 camera mounts are made for: the overhead mount names [this module](https://www.amazon.de/dp/B0CLRJZG8D) as its tested model. A bare board has no housing, so it needs a printed mount (below).

!!! note "No depth camera needed"
    LeRobot supports Intel RealSense depth cameras, but none of the policies in LeRobot 0.7 uses the depth image. A RealSense only pays off for later experiments; better light and rigid mounts improve training more.

## Mount the wrist camera

The wrist camera sits on the follower's wrist and looks along the jaws. The official hardware repository has three printable mounts for bare camera boards, all made for **32 × 32 mm USB camera modules** fixed with four M2 screws.

**First, check your camera board.** Measure the board and the distance between its screw holes, centre to centre:

| Board | Typical camera | Fits the mounts below |
| --- | --- | --- |
| 32 × 32 mm | The module this guide uses, most "32 × 32 UVC module" listings, the module in Seeed's SO-ARM101 Kit Pro | Yes. All official 32 × 32 mounts, wrist and overhead, have the same hole pattern, about 25 × 27 mm (measured from the STL files); compare with your board before printing. |
| 38 × 38 mm | Seeed "RGB USB Camera-100°-720P" (OV9732, SKU 100079619) | Not as printed. The board is larger than the mounting plate, so its holes do not line up. It needs an adapter plate or a mount made for its hole pattern. |

<div class="arms" markdown>
<figure markdown>
![Hex-nut wrist camera mount: an angled bracket with a camera plate on one side and two M3 holes on the other](assets/cameras/wrist-mount-hexnut.png)
<figcaption><strong>A. Hex-nut mount (SO-101)</strong> · Add-on bracket. TheRobotStudio/SO-ARM100, Apache-2.0.</figcaption>
</figure>
<figure markdown>
![Integrated wrist camera mount: a replacement wrist part with the fixed finger and a camera plate in one piece](assets/cameras/wrist-mount-integrated.png)
<figcaption><strong>B. Integrated mount</strong> · Replaces the wrist part. Conor McGartoll & Philip Fung, TheRobotStudio/SO-ARM100, Apache-2.0.</figcaption>
</figure>
<figure markdown>
![Plug-on wrist camera mount: a camera plate on an arm that plugs into the gripper](assets/cameras/wrist-mount-plug.png)
<figcaption><strong>C. Plug-on mount</strong> · Made for the SO-100. TheRobotStudio/SO-ARM100, Apache-2.0.</figcaption>
</figure>
</div>

| | A. Hex-nut mount | B. Integrated mount | C. Plug-on mount |
| --- | --- | --- | --- |
| Files | [`SO-ARM101_camera_wrist_mount.stl`](https://github.com/TheRobotStudio/SO-ARM100/tree/main/Optional/SO101_Wrist_Cam_Hex-Nut_Mount_32x32_UVC_Module) (STEP included) | [`Wrist_Cam_Mount_32x32_UVC_Module_SO101.stl`](https://github.com/TheRobotStudio/SO-ARM100/tree/main/Optional/Wrist_Cam_Mount_32x32_UVC_Module) | [`SO-ARM100_Plug_camera.stl`](https://github.com/TheRobotStudio/SO-ARM100/tree/main/Optional/Wrist_Cam_Plug_Mount_32x32_UVC_Module) (STEP included) |
| How it attaches | Two M3 × 8 mm screws into two M3 nuts in the hex recesses of the stock wrist part | Replaces the stock wrist part (`Wrist_Roll_Follower_SO101`) | Plugs into the gripper and is held with M2 screws |
| Screws | 2 × M3 × 8, 2 × M3 nuts, 4 × M2 for the camera | 4 × M2 for the camera | 8 × M2 |
| Work | Take the gripper servo out to insert the nuts | Take the wrist apart and rebuild it on the new part | None on the arm |
| Choose it when | You keep the stock wrist part: **the default for the SO-101** | You reprint the wrist anyway | Only for an SO-100; the fit on the SO-101 is not documented |

The M2 screws are the small ones left over from the Feetech servos.

**Print:** PLA, as oriented in the file, with tree supports and about 40 % infill, so the camera does not wobble.

**Assembly of mount A:**

1. Remove the gripper servo (motor 6) from the wrist part. The moving jaw can stay on the servo.
2. Press the two M3 nuts into the hex recesses of the wrist part.
3. Put the servo back with its original screws.
4. Fix the mount with the two M3 × 8 mm screws.
5. Screw the camera board to the plate with four M2 screws, lens through the opening.

**Then:** route the camera cable along the arm with some slack at every joint, and move the arm through its full range by hand once to check that the cable never pulls. Focus the lens by hand: it ships blurry. Turn it until the jaws look sharp in the live view later in this chapter, then leave it.

!!! warning "Grippers that replace the wrist part"
    Mount B replaces the same part as the Compliant Gripper and the soft fin-ray gripper in [chapter 10](10-gripper.md), so it cannot be combined with them. Mount A needs the nut recesses of the stock wrist part; check that a replacement wrist part has them before relying on it. Settle gripper and camera mount together, before the first recording: the policy learns the exact view of the wrist camera.

If you replaced the wrist part or took the gripper servo out, check the follower calibration ([chapter 6](06-calibration.md)) before recording.

## Top and side cameras

The top and side cameras need a rigid stand that nobody bumps; their positions for the training task are in [chapter 11](11-task-kit.md). This guide uses tripods and clamp arms with Arca-Swiss quick-release clamps, so the bare camera boards get a printed holder with an Arca-Swiss dovetail.

### Arca-Swiss camera holder

<div class="arms" markdown>
<figure markdown>
![Arca-Swiss camera holder from the front: an upright plate with a square lens opening on a dovetail foot](assets/cameras/arca-mount-front.png)
<figcaption><strong>Front</strong> · The lens looks through the opening.</figcaption>
</figure>
<figure markdown>
![Arca-Swiss camera holder from behind: four screw bosses for the camera board and a hex nut pocket in the foot](assets/cameras/arca-mount-back.png)
<figcaption><strong>Back</strong> · Camera board on the four bosses; nut pocket for a 1/4″ tripod screw.</figcaption>
</figure>
</div>

A 44 × 42 mm plate holds the 32 × 32 mm board on four bosses, with the lens through an 18 mm opening. The foot is a 45 mm long Arca-Swiss dovetail that clamps directly in any Arca clamp, so the tripod head or ball head sets the angle (about 45° down for the top camera, level for the side camera). A hex pocket under the foot takes a 1/4″-20 nut, so the holder also fits a plain tripod screw.

| File | Use |
| --- | --- |
| [`hardware/arca-camera-mount/so101_arca_camera_mount.stl`](https://github.com/kreuzhofer/so101-guide/blob/main/hardware/arca-camera-mount/so101_arca_camera_mount.stl) / [`.3mf`](https://github.com/kreuzhofer/so101-guide/blob/main/hardware/arca-camera-mount/so101_arca_camera_mount.3mf) | For the slicer |
| [`hardware/arca-camera-mount/so101_arca_camera_mount.step`](https://github.com/kreuzhofer/so101-guide/blob/main/hardware/arca-camera-mount/so101_arca_camera_mount.step) | For other CAD programs |
| [`hardware/arca-camera-mount/so101_arca_camera_mount.sc`](https://github.com/kreuzhofer/so101-guide/blob/main/hardware/arca-camera-mount/so101_arca_camera_mount.sc) | SolidCraft source with all sizes as parameters |

**Print:** PLA or PETG, standing on the dovetail as in the file, no supports. Use 4 perimeters and about 40 % infill: the clamp presses on the dovetail flanks.

**Assembly:**

1. Optionally press a 1/4″-20 hex nut into the pocket from above, before mounting the camera.
2. Put the camera board on the bosses from behind, lens through the opening, and fix it with four M2 screws (the servo screws work).
3. Clamp the dovetail in the Arca clamp. Tighten firmly but not hard: the dovetail is plastic.

The dovetail is 37.6 mm wide, 0.2 mm per side under the nominal 38 mm, so it slides into screw clamps easily. A lever clamp set for metal plates may need readjusting. The board's hole spacing (24.6 × 27 mm) is the one measured from the official 32 × 32 mounts. Both are parameters (`arca_w`, `hole_x`, `hole_z`) in the SolidCraft file. This holder is a new design for this guide and has not been printed yet.

### Other stands

- A desk clamp arm or a small tripod with a ball head. Seeed sells a [camera mount for the SO-101](https://www.seeedstudio.com/Robot-Arm-Camera-Mount-for-LeRobot-SO-10%26reBot-B601-p-7003.html) built this way (aluminium profile, ball head, 1/4″ thread).
- The official printable [overhead mount for 32 × 32 modules](https://github.com/TheRobotStudio/SO-ARM100/tree/main/Optional/Overhead_Cam_Mount_32x32_UVC_Module), which puts the camera straight above the workspace on a printed base under the follower; a [webcam version](https://github.com/TheRobotStudio/SO-ARM100/tree/main/Optional/Overhead_Cam_Mount_Webcam) exists too. It looks straight down rather than at 45°, so it gives a different view from the one chapter 11 uses.

The SO-ARM100 repository also has wrist mounts for RealSense D405 and D435 cameras and for a Vinmooog webcam, under [Optional hardware](https://github.com/TheRobotStudio/SO-ARM100#optional-hardware).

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

[`env.sh`](https://github.com/kreuzhofer/so101-guide/blob/main/env.sh) builds the variable `CAMERAS` from these three paths, with 640 × 480, 30 frames per second and MJPEG. Every recording, training and rollout command in this guide passes `--robot.cameras="$CAMERAS"`, so all of them use the same camera set. Check it:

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

- [ ] Wrist camera board fits the mount; mount printed and fixed, cable free through the full range of motion
- [ ] Wrist camera lens focused on the jaws
- [ ] All three cameras listed by `lerobot-find-cameras opencv`
- [ ] Stable `by-path` names written into `env.local.sh`, cables labelled
- [ ] `echo "$CAMERAS"` shows three cameras with your paths
- [ ] Live view shows all three images during teleoperation
- [ ] 30-minute soak test without USB disconnects
- [ ] Cameras fixed in their final position
