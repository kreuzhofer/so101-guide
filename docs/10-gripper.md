# 10. Gripper upgrades

The stock jaws are printed PLA: hard and smooth. Smooth plastic objects slip out of them, and the gripper has no force sensor. It simply closes until the servo stalls. This chapter compares the free options that make the grip softer and stickier, so you can choose one **before** you record any training data.

!!! warning "Choose once, then keep it"
    The wrist camera sees the fingers in every frame, so a policy learns what its gripper looks like. A builder who swapped grippers after training saw the success rate of an unchanged policy fall from 96 % to 92 %. Change the gripper before recording, or plan to record again.

## The options at a glance

| Option | What changes | Material | Extra parts | Effort |
| --- | --- | --- | --- | --- |
| [A. Grip tape](#a-grip-tape-on-the-stock-jaws) | Nothing is replaced | Anti-slip tape | Tape | Minutes |
| [B. TPU jaw pads](#b-tpu-jaw-pads-from-this-guide) | Six pads on the stock jaws | TPU 95A | Thin double-sided tape | One short print |
| [C. Compliant Gripper](#c-compliant-gripper-official) | Both jaw parts, same shape | TPU 95A | None | Two long TPU prints |
| [D. Soft fin-ray fingers](#d-soft-fin-ray-fingers-xlerobot) | Both jaws, new finger shape | PLA base, TPU 95A fingers | 2 × M3 screws | One PLA and one TPU print |
| [E. Parallel gripper](#e-parallel-gripper-robonine) | Whole gripper, new mechanism | PLA | Rods, bearings, screws | A weekend |

In the images, orange marks parts printed in TPU and grey marks PLA.

Options A and B keep the stock geometry, so the gripper calibration and the arm's reach stay as they are. C keeps the outer shape but makes the whole end piece soft. D and E change the finger geometry, so datasets recorded with stock jaws do not transfer to them.

## A. Grip tape on the stock jaws

<div class="arms" markdown>
<figure markdown>
![Stock SO-101 jaws with grip tape on the inner faces](assets/training/gripper-a-tape.png)
<figcaption><strong>Tape on the gripping faces</strong> · fixed finger (right) and moving jaw (left). Stock parts: TheRobotStudio SO-ARM100, Apache-2.0.</figcaption>
</figure>
</div>

The official hardware repository recommends 3M anti-slip tape for more friction. Cut it to the shape of each gripping face: the inner face of the fixed finger and the inner face of the moving jaw. Both faces are stepped; follow the steps rather than bridging them.

The repository does not name a specific product. 3M Safety-Walk anti-slip tape, 25 mm (1 inch) wide, comes in two surfaces that suit a gripper:

| Surface | Grips | amazon.com | amazon.de |
| --- | --- | --- | --- |
| Coarse, mineral grit (general purpose) | Strongest grip on hard, smooth objects such as printed parts; scratches soft surfaces | [3M Safety-Walk Indoor/Outdoor Tread, gray, 1 in × 15 ft](https://www.amazon.com/dp/B00006IF7M) | [3M Safety-Walk Universal 610, black, 25.4 mm × 1 m](https://www.amazon.de/dp/B07Q351KT3) |
| Fine, rubbery (resilient, for wet areas) | Softer grip without abrasion; better for delicate objects | [3M Safety-Walk Tread for Bath and Shower, white, 1 in × 15 ft](https://www.amazon.com/dp/B07NP4F5TD) | [3M Safety-Walk Nasszone fein, transparent, 25 mm (SW3TR25)](https://www.amazon.de/dp/B0049MK2Z8) |

Each gripping face needs only a few centimetres, so the smallest roll lasts for many replacements. Prices and pack sizes vary a lot between sellers; check the listing before ordering. For the task kit in [chapter 11](11-task-kit.md), start with the coarse tape.

- Clean the faces with isopropyl alcohol first.
- Leave the rounded tips bare, or the tape peels from there.
- Replace the tape when it gets shiny; worn tape grips worse than bare PLA.

## B. TPU jaw pads from this guide

<div class="arms" markdown>
<figure markdown>
![Three TPU pads on the fixed finger](assets/training/pads-fixed-jaw.png)
<figcaption><strong>Fixed finger</strong> · pads F1 to F3, base to tip.</figcaption>
</figure>
<figure markdown>
![Three TPU pads on the moving jaw](assets/training/pads-moving-jaw.png)
<figcaption><strong>Moving jaw</strong> · pads M1 to M3, base to tip.</figcaption>
</figure>
</div>

Six flat pads, 1.5 mm thick, one for each step of the two gripping faces. Their outlines were measured from the stock STL files, so they cover each face with a 0.25 mm margin. Grooves across the front resist objects sliding out of the jaws. Small pins on the back locate each pad in the row of 1.5 mm holes that the stock jaws already have.

![The six pads laid out for printing, grooved side down](assets/training/pads-print-layout.png)

| File | Use |
| --- | --- |
| [`hardware/gripper-pads/so101_tpu_jaw_pads.3mf`](https://github.com/kreuzhofer/so101-guide/blob/main/hardware/gripper-pads/so101_tpu_jaw_pads.3mf) | All six pads, ready for the slicer |
| [`hardware/gripper-pads/so101_tpu_jaw_pads.stl`](https://github.com/kreuzhofer/so101-guide/blob/main/hardware/gripper-pads/so101_tpu_jaw_pads.stl) | The same as one STL |
| [`hardware/gripper-pads/stl/Pad_*.stl`](https://github.com/kreuzhofer/so101-guide/tree/main/hardware/gripper-pads/stl) | One file per pad |
| [`hardware/gripper-pads/so101_tpu_jaw_pads.sc`](https://github.com/kreuzhofer/so101-guide/blob/main/hardware/gripper-pads/so101_tpu_jaw_pads.sc) | SolidCraft source with editable parameters |
| [`hardware/gripper-pads/so101_tpu_jaw_pads.step`](https://github.com/kreuzhofer/so101-guide/blob/main/hardware/gripper-pads/so101_tpu_jaw_pads.step) | For other CAD programs |

**Print settings:** TPU 95A, grooved side down on the bed, as in the file. 0.2 mm layers, 100 % infill, no supports, slow speed (about 20 to 30 mm/s) as usual for TPU.

**Fitting:**

1. Clean both gripping faces with isopropyl alcohol.
2. Put a piece of thin double-sided tape (VHB type) on the back of each pad and cut it around the pins. CA glue holds TPU less well.
3. Press each pad on its step, pins in the holes. F1 is the widest pad and goes at the base of the fixed finger; M3 is the pointed one and goes on the tip of the moving jaw.
4. Close the gripper by hand and check that no pad edge catches the other jaw.

The pins are 1.2 mm wide and 0.8 mm long. The holes in the stock jaws are drilled at a slight angle, so a pin may need a firm push. If one breaks off, the tape still holds the pad.

!!! note "Recalibrate after fitting pads"
    The pads make both jaws 1.5 mm thicker, so the gripper closes about 3 mm earlier. Run the follower calibration from [chapter 6](06-calibration.md) again, so that "closed" means pads touching.

The pad thickness, pin size and groove size are parameters of the SolidCraft design. To make thicker or softer pads, change `pad_t` and export again. These pads are a new design for this guide and have not been tested on a real arm yet.

## C. Compliant Gripper (official)

<div class="arms" markdown>
<figure markdown>
![Compliant Gripper: wrist part with fixed finger and moving jaw, both in TPU](assets/training/gripper-c-compliant.png)
<figcaption><strong>Compliant Gripper</strong> · Zach Tabor & Caitlin Freeman, TheRobotStudio/SO-ARM100, Apache-2.0.</figcaption>
</figure>
</div>

A drop-in replacement for both jaw parts, made at the June 2025 LeRobot hackathon and merged into the official repository. Outside it has the exact shape of the stock parts. Inside it is hollow with ribs, so the fingers bend around an object.

- **Files:** [`Optional/Compliant_Gripper`](https://github.com/TheRobotStudio/SO-ARM100/tree/main/Optional/Compliant_Gripper) in the SO-ARM100 repository: `Compliant_Moving_Jaw_SO101.stl` and `Compliant_Wrist_Roll_Follower_SO101.stl`.
- **Print:** both parts in TPU 95A, 20 % infill, with supports. Removing the supports from TPU takes patience.
- **Assembly:** exactly like the stock parts; no extra screws.

The wrist part also holds the gripper servo, so the whole end piece becomes soft. Expect less precise positioning, and check that the servo screws hold in TPU.

## D. Soft fin-ray fingers (XLeRobot)

<div class="arms" markdown>
<figure markdown>
![XLeRobot soft fin gripper: PLA wrist part and moving-jaw stub with one TPU fin finger](assets/training/gripper-d-softfin.png)
<figcaption><strong>Soft fin-ray gripper</strong> · Vector Wang, XLeRobot, Apache-2.0. One finger shown; print two.</figcaption>
</figure>
</div>

The official repository lists this design as "Compliant Gripper (new)". The stock fingers are cut off; a PLA wrist part and a PLA moving-jaw stub each carry a soft TPU finger. Fin-ray fingers bend towards an object when pressed, so they wrap around it.

- **File:** [`hardware/SO101_soft_fin.stl`](https://github.com/Vector-Wangel/XLeRobot/tree/main/hardware) in the XLeRobot repository. It holds three bodies in one file; split them in the slicer (for example *Split to objects* in Bambu Studio or PrusaSlicer).
- **Print:** the wrist part and the jaw stub in PLA; the fin finger in TPU 95A, **twice**, one for each jaw. No supports for the TPU fingers. The XLeRobot print file uses 0.2 mm layers, 15 % infill and 2 walls.
- **Extra parts:** 2 × M3 screws to fix the fingers. Grip tape on the fingers is optional.

The finger shape differs from the stock jaws, so the gripper must be calibrated again and old datasets do not apply.

## E. Parallel gripper (Robonine)

<div class="arms" markdown>
<figure markdown>
![Robonine parallel gripper parts: main frame, two jaw carriers, two gear racks and a gear](assets/training/gripper-e-robonine.png)
<figcaption><strong>Parallel gripper parts</strong> · Copyright (c) 2025 Robonine, CERN-OHL-P-2.0.</figcaption>
</figure>
</div>

A different mechanism: both jaws slide in parallel on steel rods, driven by a gear and two racks. It opens 84 mm, and the authors state about 120 N of grip force and about US$ 50 for the parts.

- **Files:** [roboninecom/SO-ARM100-101-Parallel-Gripper](https://github.com/roboninecom/SO-ARM100-101-Parallel-Gripper). Hardware under CERN-OHL-P-2.0, documentation CC-BY-4.0.
- **Extra parts:** Ø6 × 125 mm rods, MF106ZZ bearings and screws, as listed in the repository.
- **Setup:** the repository asks you to set the gripper servo's maximum torque limit; follow its instructions.

It replaces the whole gripper and changes how the gripper value maps to the opening. Treat it as a separate project, not a quick upgrade.

## Not covered here

- **Seeed Studio "SO-ARM101 Pro Flexible Gripper"**: TPU fingers on a PLA base, about US$ 14, also part of Seeed's Pro kit. Seeed sells it as printed parts; no files are published.
- **MakerWorld designs**, for example a fin-ray jaw (model 2075813) and TPU finger pads. Their files are free to download but not under an open license, so this guide only links them.

## Test before you choose

A short grasp test tells you more than any description:

1. Print the task objects from [chapter 11](11-task-kit.md).
2. Teleoperate 20 grasps per object with the leader arm: lift 10 cm, shake gently, put down.
3. Count the grasps where the object slipped or rotated.

Run the test with each option you are considering, then mount the winner and leave it on for all recordings.

## Checklist

- [ ] Gripper option chosen and grasp test written down
- [ ] Gripper mounted and screws checked
- [ ] Follower calibrated again if the jaw geometry changed (options B to E)
- [ ] Follow-me demo from chapter 7 runs with the new gripper
