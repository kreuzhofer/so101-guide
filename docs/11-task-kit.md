# 11. Task kit and workcell

A policy learns one scene. This chapter sets that scene up: four printed objects, two buckets, fixed positions for everything, steady light and three cameras. Everything in the training chapters refers to this setup.

## The two training stages

The kit supports a task that grows in two steps. Each step adds one new difficulty.

| Stage | Task | What the policy must learn |
| --- | --- | --- |
| 1 | Put the **cube** and the **cylinder** into the white bucket. Leave the cross and the ring on the table. | Pick and place, and tell targets from distractors |
| 2 | Put the **cube** into the white bucket and the **cylinder** into the black bucket. Leave the cross and the ring on the table. | Choose the right bucket for each object |

Stage 2 does not need language: which bucket is right follows from what the object looks like, so a policy without a language input (such as ACT) can learn it. Language only becomes necessary when the *instruction* decides what to do, for example "only the red ones today". That comes later, in [chapter 16](16-roadmap.md).

## The objects and buckets

![The task kit: a white and a black bucket, a red cube, a blue cylinder, a yellow cross and a green ring](assets/training/task-kit.png)

| Part | Size | Colour | Stage 1 | Stage 2 |
| --- | --- | --- | --- | --- |
| Cube | 30 mm edge | Red | Target → white bucket | Target → white bucket |
| Cylinder | Ø 30 mm, 40 mm high | Blue | Target → white bucket | Target → black bucket |
| Cross | 40 × 40 mm, 25 mm high, arms 14 mm | Yellow | Ignore | Ignore |
| Ring | Ø 40 / 20 mm, 20 mm high | Green | Ignore | Ignore |
| Bucket | 110 mm square, 50 mm high, foot flange 134 mm | White and black | — | — |

The objects differ in **shape and colour**, so the cameras can tell them apart from any angle. Every object has a pair of parallel faces 30 mm or less apart, so the stock jaw can close on it. The ring can also be picked by its wall.

**Files:** [`hardware/task-kit/stl/`](https://github.com/kreuzhofer/so101-guide/tree/main/hardware/task-kit/stl) for the slicer, [`hardware/task-kit/step/`](https://github.com/kreuzhofer/so101-guide/tree/main/hardware/task-kit/step) for CAD, and [`hardware/task-kit/task_kit.py`](https://github.com/kreuzhofer/so101-guide/blob/main/hardware/task-kit/task_kit.py) to change sizes.

**Printing:**

- PLA, 0.2 mm layers, 3 walls, 15 % infill. No supports needed.
- Print **two of each object**, so you can show two targets at once and have a spare.
- Use matte filament where you can. Shiny surfaces reflect the lights and look different from every angle.
- Pick bucket colours that differ from all four objects and from your table. If your table is white or black, use other colours and write the change down; the policy does not care about the names, only about consistency.

## Lay out the workcell

<div class="diagram">
<svg viewBox="0 0 640 330" role="img" aria-label="Top view of the workcell: the follower base at the bottom centre, the white bucket on the left, the black bucket on the right, the object zone in front of the base, the top camera above the zone and the side camera to the right.">
  <rect class="box" x="20" y="20" width="600" height="290" rx="10"/>
  <text class="small" x="34" y="42">Table, top view</text>

  <rect class="box-accent" x="280" y="240" width="80" height="50" rx="6"/>
  <text x="320" y="262" text-anchor="middle" font-weight="600">Follower</text>
  <text class="small" x="320" y="279" text-anchor="middle">base</text>

  <rect class="box" x="70" y="150" width="90" height="90" rx="10"/>
  <text x="115" y="192" text-anchor="middle" font-weight="600">White</text>
  <text class="small" x="115" y="210" text-anchor="middle">bucket</text>

  <rect class="box" x="480" y="150" width="90" height="90" rx="10"/>
  <text x="525" y="192" text-anchor="middle" font-weight="600">Black</text>
  <text class="small" x="525" y="210" text-anchor="middle">bucket</text>

  <rect class="box" x="220" y="70" width="200" height="120" rx="8" stroke-dasharray="6 5"/>
  <text x="320" y="122" text-anchor="middle" font-weight="600">Object zone</text>
  <text class="small" x="320" y="140" text-anchor="middle">objects start anywhere in here</text>

  <circle class="dot" cx="320" cy="56" r="9"/>
  <text class="small" x="334" y="52">top camera, above and in front</text>
  <circle class="dot" cx="596" cy="110" r="9"/>
  <text class="small" x="590" y="88" text-anchor="end">side camera</text>

  <path class="wire" d="M320 240 V190"/>
  <text class="mono" x="328" y="222">15–25 cm</text>
</svg>
</div>

- **Clamp the follower** to the table, as for the follow-me demo. The leader stays outside the cameras' view.
- **Fix the buckets.** Screw or tape them down through the four holes in the foot flange. A bucket that moves between episodes teaches the policy a moving target, and an arm can knock over a loose one.
- **Mark the object zone** with thin tape at its corners. Choose the size by testing: every point in it must be reachable with the gripper pointing down. Start with an area about 20 × 12 cm, 15 to 25 cm in front of the base.
- **Use a plain, matte table surface** in a colour none of the objects has. A cutting mat or a sheet of matte card works well.
- **Keep the background calm.** Anything behind the scene that moves or changes colour (people, a monitor, a curtain) shows up in the top and side cameras.

## Light

Light changes are the most common reason a working policy suddenly fails.

- Use **two diffuse lights**, one on each side, so the gripper casts no hard shadow on the objects.
- Close the blinds, or plan for daylight changes: record half the episodes with daylight and half in the evening with only your lamps (see [chapter 12](12-recording.md)).
- Do not change bulbs or lamp positions during a project.

## Cameras for training

[Chapter 8](08-cameras.md) sets up the three cameras and their stable device names. For training they go here:

| Camera | Name | Position | It must see |
| --- | --- | --- | --- |
| Wrist | `wrist` | On the follower's gripper | The jaws and the object just before grasping |
| Top | `top` | Above the object zone, tilted about 45° towards the arm | The whole object zone and both buckets |
| Side | `side` | Level with the table, to one side | Height: is the object lifted, is it above the bucket |

Mount the top and side cameras rigidly, on a stand or a clamp arm that nobody touches; the [Arca-Swiss holder](08-cameras.md#arca-swiss-camera-holder) fits tripods and clamp arms with Arca clamps. After the first recording session, do not move them again for this task.

**The camera test:** record ten seconds and play it back. Could you do the task yourself, looking only at the three images? If not, move a camera before you record anything.

## Checklist

- [ ] Two of each object and two buckets printed
- [ ] Buckets fixed to the table, object zone marked
- [ ] Two diffuse lights in place
- [ ] Three cameras mounted rigidly; the camera test passes
- [ ] Every corner of the object zone reached with the follower in teleoperation
