# Improvement roadmap

Status of each stage. A stage is done when its exit criterion is met and the conclusion is written into the guide.

| # | Stage | Exit criterion | Guide chapter | Status |
| --- | --- | --- | --- | --- |
| 0 | Hardware: three cameras on stable paths, soak test, light, loop rate | 30 min soak test without USB disconnects; teleop at 30 Hz with cameras | 8, 11 | open |
| 0b | Gripper choice | Grasp test (20 grasps × 4 objects) for options A, B and at least one of C/D; winner mounted | 10 | open |
| 1 | ACT baseline, stage 1 task | Fixed 30-trial test run, failure codes recorded | 12–14 | open |
| 2 | Smooth motion | Temporal ensembling and interpolation compared on the same test | 14 | open |
| 3 | Data loop and DAgger | Stage 1 at 25/30 or better in both light conditions | 15 | open |
| 3b | Stage 2 task (two buckets) | Stage 2 at 25/30 or better | 15 | open |
| 4 | VLA (SmolVLA, pi0.5 LoRA) with RTC, multi-task by language | Beats ACT on the same tests; nonsense instruction changes behaviour | 16 | open |
| 5 | Target hint (YOLO box) | Only if wrong-object failures remain after stage 4 | 16 | open |
| 6 | Augmentation and GR00T N1.7 comparison | Light robustness measured | 16 | open |
| 7 | Simulation: LeIsaac on the RTX 5090 PC, Mimic | Sim data measurably improves the real test | 16 | open |
| 8 | Cosmos on the B300 cluster | Exploratory | 16 | open |

## Open questions

- Wrist camera: the cameras are 32 × 32 mm modules (Amazon B0CLRJZG8D, the overhead mount's tested model). Confirm on the first print that their holes match the mounts' measured 25 × 27 mm pattern.
- Arca-Swiss camera holder: check on the first print that the 37.6 mm dovetail clamps firmly without play in the tripod and clamp-arm clamps, and that the board fits the bosses.
- Pin holes of the stock jaws are drilled at an angle (about 20° from the face normal). The TPU pads use short 0.8 mm pins for that reason. Check the fit on a real print.
- Isaac Sim needs RT cores; confirm whether any cluster nodes besides B300 can run it, or keep simulation on the RTX 5090 PC.
- Cluster: outbound internet from compute nodes? Container runtime (Enroot/Pyxis, Apptainer)?
- Spark USB stability under three cameras: which DGX OS build is installed, and does the soak test pass?
- pi0.5 training speed on the Spark vs the RTX 5090 PC: measure a few hundred steps on each before planning long runs.
