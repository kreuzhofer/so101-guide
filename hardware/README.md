# Printable parts

Parts designed for this guide. Chapters 8, 10 and 11 explain how to print and use them.

| Folder | Content | Source |
| --- | --- | --- |
| `arca-camera-mount/` | Holder for a 32 × 32 mm camera board with an Arca-Swiss dovetail and a 1/4″-20 nut pocket | SolidCraft design `so101_arca_camera_mount.sc` |
| `gripper-pads/` | Six grooved TPU pads for the stock SO-101 jaws, with locating pins | SolidCraft design `so101_tpu_jaw_pads.sc`, built from `pad_outlines.py` |
| `task-kit/` | Four training objects and a bucket | CadQuery script `task_kit.py` |
| `render.py` | Renders STL files to the PNG images used in the guide | |

Each folder holds the source, a STEP file for other CAD programs, and STL or 3MF files for the slicer.

## Rebuilding

```bash
# Task kit: writes stl/ and step/
uv run --with cadquery python hardware/task-kit/task_kit.py

# Gripper pads: writes pads_batch.json; run it in SolidCraft (MCP batch tool) on an empty design
uv run --with shapely python hardware/gripper-pads/pad_outlines.py
```

The pads are also editable directly in SolidCraft: pad thickness, pin size and groove size are user parameters of `so101_tpu_jaw_pads.sc`.

The Arca-Swiss camera holder is built directly in SolidCraft. Dovetail width (`arca_w`), plate size, board hole spacing (`hole_x`, `hole_z`), pilot hole size and nut pocket are user parameters of `so101_arca_camera_mount.sc`; change them there and export STL and STEP again.

## Geometry sources

The pad outlines and pin positions were measured from the stock jaws `Moving_Jaw_SO101.stl` and `Wrist_Roll_Follower_SO101.stl` of [TheRobotStudio/SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) (Apache-2.0). The renders of third-party grippers in `docs/assets/training/` show their authors' designs; the credits are listed under each image in chapter 10.
