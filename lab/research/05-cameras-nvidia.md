# 05 – Cameras (incl. RealSense) and NVIDIA tooling for less teleoperation

Research date: 2026-11-29. Target stack: LeRobot 0.7.0 (released 2026-11-05), SO-101 leader/follower, NVIDIA DGX Spark (aarch64, GB10, 128 GB unified memory, DGX OS), Slurm cluster with B300 for big jobs.

Legend: **[V]** = verified against primary source (official docs, source code, PyPI, vendor page) during this research. **[S]** = secondary source (blog, retailer, forum user report). **[U]** = unverified / my inference / from prior knowledge, needs a hands-on check.

---

## Part A – Cameras

### A1. The camera Seeed recommends/sells for the SO-ARM101

Seeed has two relevant cameras. Neither page gives a full datasheet, so check which one you have:

| | Seeed "RGB USB Camera 100° 720P" (SKU 100079619) | "32×32 mm USB camera" in SO-ARM101 Assembled Kit Pro |
|---|---|---|
| Sensor | OmniVision OV9732, 1 MP [S] | not stated |
| Resolution / fps | 1280×720 @ 30 fps **MJPEG**; YUY2 only 10 fps at 720p [S] | not stated [U: usually 640×480 to 1080p MJPEG modules] |
| FOV | 100° wide angle (diagonal assumed) [S] | not stated |
| Focus / shutter | manual focus, rolling shutter, auto exposure + white balance [S] | – |
| Interface | USB 2.0 UVC, driver-free on Linux/Windows [S] | UVC [S] |
| Size / cable | 38×38×16 mm board, 2 m cable [S] | 32×32 mm board |

Sources: Seeed datasheet PDF https://files.seeedstudio.com/Bazaar/product_pdf/100079619.pdf (binary, not machine-readable here); OpenELAB listing https://openelab.io/products/seeed-studio-rgb-usb-camera-100-degree-720p-ov9732-so-arm101 ; Hubtronics spec table https://hubtronics.in/seeed-rgb-usb-camera ; Kit Pro page https://www.seeedstudio.com/SO-ARM-101-Assembled-Kit-Pro-p-6691.html.

Notes:
- Seeed's own FAQ says "any 720p or higher USB webcam" works with the LeRobot tutorials, and advises using **cameras from different manufacturers** because identical models can swap `/dev/video*` paths [V, kit page]. Work-around for identical cameras: address them by `/dev/v4l/by-path/...` (USB port path) rather than index [U, standard Linux practice].
- The SO-ARM100 repo (TheRobotStudio) has wrist mounts for 32×32 UVC modules (three styles), **RealSense D405** and **D435/D435i** wrist mounts, a Vinmooog webcam mount, and overhead mounts for webcam / 32×32 module [V] https://github.com/TheRobotStudio/SO-ARM100.
- Seeed also sells a desk-clamp camera mount (top/side view) for SO-101 that holds USB, RealSense, Orbbec cameras [S] https://www.seeedstudio.com/Robot-Arm-Camera-Mount-for-LeRobot-SO-10%26reBot-B601-p-7003.html.
- Always force **MJPEG** (`fourcc: MJPG` in the OpenCV camera config) with these modules: YUY2 at 720p drops to 10 fps and uses much more USB bandwidth.

### A2. RealSense support in LeRobot 0.7.0

- **Camera type:** `intelrealsense` in CLI/YAML (`--robot.cameras="{wrist: {type: intelrealsense, serial_number_or_name: '...', width: 640, height: 480, fps: 30, use_depth: true}}"`). Python classes `RealSenseCamera` / `RealSenseCameraConfig` in `lerobot.cameras.realsense` [V] https://huggingface.co/docs/lerobot/cameras. Discovery: `lerobot-find-cameras realsense` [V]. (Type string confirmed: `@CameraConfig.register_subclass("intelrealsense")` in `cameras/realsense/configuration_realsense.py` [V].)
- Config fields: `serial_number_or_name`, `fps`, `width`, `height`, `color_mode`, `use_depth` (default False), `rotation`, optional manual `exposure`, `gain`, `white_balance` [V]. Manual colour controls need a dedicated RGB module, so they raise an error on the **D405** (no separate RGB sensor) [V, docs].
- **Depth recording works end-to-end in 0.7**: `SOFollower` adds a `<cam>_depth` feature of shape (H, W, 1) when a depth camera has `use_depth=True` [V, `robots/so_follower/so_follower.py`]. Depth is stored as its own video stream: clipped to `[depth_min, depth_max]`, log-quantised to 12 bit, `gray12le`, HEVC Main 12, **lossless by default**; dequantised on load (`--dataset.depth_output_unit=mm|m`) [V] https://huggingface.co/docs/lerobot/video_encoding_parameters#depth-streams.
- **Does any policy actually use sensor depth? No.** I grepped all 35 policy packages in the v0.7.0 source (ACT, Diffusion, SmolVLA, pi0, pi0.5, pi0-FAST, GR00T N1.7, X-VLA, Cosmos3, etc.) [V]. "depth" hits are transformer layer depth. The only depth-related logic is in LingBot-VLA v2, which computes *estimated* depth from RGB (MoGe-2 + MoRGBD teacher) as an auxiliary training target. It does not read a depth camera.
- **Pitfall [U]:** `dataset_to_policy_features` maps every `image`/`video` feature, including depth, to `FeatureType.VISUAL`. So a recorded `front_depth` stream may be fed to the policy as an extra one-channel "camera". ImageNet-pretrained backbones (ACT ResNet-18, VLM vision towers) expect 3 channels. Either don't record depth, or exclude/rename the depth feature at training time. Test this before recording a large dataset.
- Bottom line: with LeRobot 0.7 a RealSense is **an RGB camera with optional depth logging**. Depth only helps if you write your own policy or preprocessing (RGB-D ACT variant, point-cloud policies such as DP3, which are not in LeRobot).

### A3. RealSense on DGX Spark (aarch64) – real problems

1. **Packaging conflict (hard blocker for `pip install lerobot[intelrealsense]`) [V].**
   - LeRobot 0.7.0 `pyproject.toml`: `requires-python = ">=3.12"` and `intelrealsense = ["pyrealsense2>=2.55.1.6486,<2.57.0 ; sys_platform != 'darwin'", ...]`. `main` has the same pin.
   - PyPI aarch64 wheels: 2.55.x–2.56.5 ship only cp39/cp310 aarch64 wheels. **cp312 aarch64 wheels exist only from 2.57.7 (2026-03) onward**, latest 2.59.2.11152 (2026-11-15) [V, PyPI JSON API https://pypi.org/project/pyrealsense2/].
   - So on Spark the extra cannot resolve. Work-around: install LeRobot without the extra, then `pip install "pyrealsense2>=2.59"` (overriding the pin), or build librealsense from source with `-DBUILD_PYTHON_BINDINGS=ON -DFORCE_RSUSB_BACKEND=ON`. Whether LeRobot's RealSense code works with 2.57+ APIs is **[U]** (probably fine; the pin looks conservative).
   - PyPI notes the aarch64 wheels are **CUDA builds tied to JetPack releases** (cp312 = JetPack 7). Whether the JetPack-7 (SBSA/CUDA 13) wheel runs cleanly on DGX OS is **[U]**. If GPU paths (align, point cloud) fail, build from source or use CPU paths.
   - A community report runs D435 on DGX Spark/Dell GB10 with librealsense 2.56.5 and 2.57.4 **built from source with RSUSB** [S] https://forums.developer.nvidia.com/t/realsense-d435-on-dell-gp10-dgx-spark/351088.
2. **DGX Spark xHCI "HC died" USB bug (affects all USB cameras, not only RealSense) [S].**
   - Reports from Dec 2025 onward: D435i streaming 640×480@30 RGB+depth (and RGB only), ZED cameras and a USB-3 HDMI capture card crash the GB10's USB host controller. This takes down every device on that controller, so the follower and leader arms on the same bus go too. Intermittent RealSense disconnects that need a reboot were also reported.
   - Root cause per one user: an endpoint-0 control transfer after streaming starts. NVIDIA said in Mar 2026 the bug was identified, and on **2026-07-20 that it "should be fixed" in the July update**. One user still saw it after a full update in Aug 2026. No confirmed resolution in the thread.
   - Work-arounds reported: force USB 2 (lower res/fps), reset the device before streaming, avoid control transfers (e.g. changing exposure) while streaming. Powered hubs did **not** help.
   - Threads: https://forums.developer.nvidia.com/t/dgx-spark-xhci-controller-hc-died-crashes-with-realsense-d435i-streaming-30fps-depth-rgb/355453 ; https://support.realsenseai.com/hc/en-us/community/posts/46450060373779
   - **Guide action:** update DGX OS / firmware via DGX Dashboard first, then run a 30-min soak test with all cameras + both arms before recording datasets.
3. Spark has only **4 USB-C ports, one of which is power delivery** [V] https://docs.nvidia.com/dgx/dgx-spark/hardware.html. Speeds and controller layout aren't documented. Plan on a hub, and check the topology with `lsusb -t`.

### A4. USB bandwidth with 3–4 cameras

- The Linux error `VIDIOC_STREAMON: No space left on device` (ENOSPC, -28) is a USB **isochronous bandwidth reservation** failure, not disk space. UVC cameras often reserve far more than they need, especially in uncompressed YUYV [S] (NVIDIA/TI forum threads, e.g. https://forums.developer.nvidia.com/t/cannot-stream-2-usb-cameras-no-space-left-on-device-28/75084).
- USB-2 UVC cameras behind one USB-2 hub (or one USB-2 transaction translator) share 480 Mbit/s. Three uncompressed 720p streams cannot fit. Three MJPEG 640×480@30 streams normally fit [S/U].
- Practical rules for the guide:
  1. Always MJPEG for USB-2 webcams.
  2. 640×480 @ 30 fps is the LeRobot doc recommendation ("enough for most tasks") [V] https://huggingface.co/docs/lerobot/cameras. Waveshare reports 3 cameras at 1080p MJPG @ 30 fps working [S] https://www.waveshare.com/wiki/SO-ARM100/101_Record_Dataset, but that's unnecessary because the policies downscale anyway (below).
  3. Spread cameras over different ports/hubs. Put a RealSense (USB 3, ~250+ Mbit/s per 640×480 RGB+depth @30 [U]) directly on its own port with a good USB-C 3.x cable.
  4. If still failing: `uvcvideo quirks=128` (FIX_BANDWIDTH) helps for *uncompressed* streams only [U, standard kernel option]. Or lower fps to 15 for the overview cameras.
  5. Use `/dev/v4l/by-path` to stop identical cameras swapping order.

### A5. What resolution do policies actually consume? (from LeRobot 0.7.0 source [V])

| Policy | Internal image size | Camera handling |
|---|---|---|
| ACT | native (ResNet-18 per camera, no fixed resize) | any number of cameras; compute grows linearly with cameras and pixels |
| SmolVLA | resize-with-padding to **512×512** | `empty_cameras` to pad missing views; base checkpoint trained on community SO-100/101 data, usually 2 views (top + wrist) |
| pi0 / pi0.5 | **224×224** | trained on base + up to 2 wrist views; `empty_cameras` supported |
| GR00T N1.7 (`groot`) | resize 256×256, crop 230×230 | `new_embodiment` tag used for SO-101 |

Recording above ~640×480 gives these policies almost nothing extra. It costs USB bandwidth, encode CPU, and disk.

### A6. Community best practice for SO-101 (ACT / SmolVLA / pi0.5)

- **Two cameras = standard:** one fixed overview ("front"/"top", ~45° down, covering the whole workspace) plus one **wrist/gripper** camera. Used by most SO-101 SmolVLA model cards ("top,wrist"), by NVIDIA's SO-101 sim-to-real course (wrist cam + Logitech C920-class external cam, ~78° HFOV, mounted 40 cm high at 45°), and by the Arm DGX Spark SmolVLA learning path [S/V] https://docs.nvidia.com/learning/physical-ai/sim-to-real-so-101/latest/05-building-workspace.html ; https://learn.arm.com/learning-paths/laptops-and-desktops/finetune-smolvla-lerobot/5-record-pick-and-place-dataset/.
- **Third camera (side view)** helps depth ambiguity for stacking/insertion. Cheap to add with the user's 3rd camera, but it increases ACT compute and must be present at deployment. For SmolVLA/pi0.5 three views map well (pi0.5 natively takes 3). I found no published SO-101 ablation measuring the benefit [U].
- LeRobot's own guidance: even diffuse lighting, rigid mounts that never move between recording and deployment, and the "could I do the task from these images alone?" test [V].
- NVIDIA's course uses a white foam-board **lightbox + CRI>90 LED bar**. This consistent-lighting trick is probably worth more than any camera upgrade [V].
- Camera naming: keep stable keys (`front`, `wrist`, `side`). GR00T N1.6 tutorials expect `front`/`wrist` [S, Seeed wiki]. SmolVLA expects `camera1..n`, handled via `--rename_map` [V, docs `rename_map.mdx`].

### A7. RealSense model choice (if buying)

| Model | Role fit | Key facts |
|---|---|---|
| **D405** | **Wrist** | ideal 7–50 cm, global shutter, ~42×42×23 mm, ~60 g, sub-mm accuracy at close range. RGB comes from the stereo imager (no separate RGB module, so no manual colour controls in LeRobot) [S/V] (https://www.intelrealsense.com/depth-camera-d405/ – site unreachable during research; figures via RS Components / RealSense community). SO-ARM100 repo has a D405 wrist mount [V]. |
| D435 / D435i | Fixed overview (or wrist at a stretch) | min depth ~28 cm at full res (sources disagree: 10–30 cm), rolling-shutter RGB, wide depth FOV; D435i adds an IMU (useless for a fixed camera) [S]. Heavier/larger on a wrist; SO-ARM100 repo has a mount [V]. |
| D455 | Fixed overview, ≥0.6 m away | longer baseline, better far-field depth, global-shutter RGB [U from prior knowledge]. NVIDIA forum answer: a D455 "would exactly match the simulated camera" in NVIDIA's SO-101 sim-to-real course (dataset key `external_D455`) [S] https://forums.developer.nvidia.com/t/physical-modelling-of-sim2real-so101-arm-project/371627. Too far-field for an SO-101 desk workspace unless mounted high. |
| (Alt.) Orbbec Gemini 305 | Wrist | 4 cm minimum, 7–50 cm ideal, 65–68 g, USB-C, launched CES 2026 [S] https://store.orbbec.com/products/gemini-305. **No LeRobot camera class** (would need a custom camera or UVC-only RGB). |

Rough prices (2026, [U]): D405 ~US$270, D435i ~US$330, D455 ~US$420.

### A8. Recommendation: is a RealSense worth it?

**Not for the core guide.** Reasons:
1. No LeRobot 0.7 policy consumes depth, so a RealSense is a pricey RGB camera for ACT/SmolVLA/pi0.5/GR00T.
2. On DGX Spark there's a packaging conflict (pin `<2.57` vs. cp312 aarch64 wheels only from 2.57.7) plus an open-ish xHCI USB crash history that hit RealSense first.
3. The 3 Seeed/UVC cameras already give the standard wrist + overview (+ side) layout used in nearly all SO-101 results.

**Better spend:** lighting (diffuse LED bar / lightbox), rigid mounts, a second-brand camera to avoid path swaps, and maybe one better overview webcam (C920-class, ~78° HFOV, to match NVIDIA's course).

**When a RealSense is worth it:** (a) you want to match NVIDIA's SO-101 sim-to-real course assets (D455 external), (b) you plan custom RGB-D / point-cloud policies or sim-to-real with depth-based Cosmos Transfer control, (c) you need global shutter on the wrist for fast motions. Then buy a **D405 for the wrist**. Optional appendix: "Advanced: RGB-D with a D405", with the pyrealsense2 override and Spark USB caveats.

---

## Part B – NVIDIA tools to reduce manual teleoperation

### B0. DGX Spark compatibility snapshot (Nov 2026)

| Tool | Runs on DGX Spark? | Notes |
|---|---|---|
| Isaac Sim 6.x | **Yes, officially** (only supported aarch64 system); pip wheels or source build | driver **580.159.03** required; 595.x crashes RTX [V/S] |
| Isaac Lab 3.0 | **Yes** (Linux aarch64 incl. Spark listed) | SkillGen, XR teleop, livestream, Cosmos Transfer1, RLinf **not supported/validated on Spark** [V] |
| Isaac Lab Mimic (MimicGen) | Not listed as unsupported [V]; probably works [U] | |
| SkillGen | **No** (cuRobo/native ext. unvalidated) [V] | x86 RTX box |
| LeIsaac | **[U]** – pins Isaac Sim 5.1 / Isaac Lab 2.3 / torch 2.7 cu128 (x86-style) | needs porting to Spark |
| Isaac Lab Arena via EnvHub | same as Isaac Sim (doc pins Isaac Sim 5.1) | humanoid tasks only, no SO-101 |
| Isaac Teleop (LeRobot example) | **Yes**, with `retargeters-lite` extra | SO-101 leader or XR; XR on Spark unvalidated |
| GR00T N1.7 `groot` policy | inference yes (Spark listed); fine-tune works with cu130 torch, slow [S] | B300 cluster for serious fine-tunes |
| Cosmos Predict 2.5 2B / Reason 2 8B | **Yes** (27.7 GB / 18.1 GB) [S] | Predict 14B froze the system |
| Cosmos Transfer 2.5 2B | **OOM on Spark** in one test (65.4 GB) [S] | now maintenance-only; Cosmos 3 supersedes |
| Cosmos 3 (Nano 16B / Super 64B / Edge 4.6B) | Edge probably, Nano tight [U] | Nano targets RTX PRO 6000 / datacenter |

Important DGX Spark caveat [S]: GPU OOM on unified memory can **freeze the whole machine** rather than kill the process (Classmethod Cosmos test). Leave headroom and set limits.

### B1. Isaac Sim

- **What:** RTX-rendered, PhysX-based robot simulator (USD).
- **Version/maturity:** Docs list 6.0.x, 6.1, **6.2.0** (current). Isaac Lab 3.0 requires Isaac Sim 6.2 [V] https://isaac-sim.github.io/IsaacLab/main/source/isaaclab/installation.html. 5.1 is now unsupported by Isaac Lab 3.0.
- **Spark:** "Isaac Sim aarch64 builds are currently only supported on DGX Spark", DGX OS 7, driver 580.159.03; cuRobo/cuMotion not supported on Spark [V] https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/requirements.html. Pip install (`isaacsim[all,extscache]==6.x`, Python 3.12, `LD_PRELOAD=/lib/aarch64-linux-gnu/libgomp.so.1`) or NVIDIA's Spark playbook source build (gcc-11, ~13 min, ≥50 GB) [V/S] https://build.nvidia.com/spark/isaac/troubleshooting. Known issues: driver 595.71 → RTX crash (moderator: use 580.159.03) [S] https://forums.developer.nvidia.com/t/isaac-sim-6-0-1-gpu-crash-on-dgx-spark-gb10-arm64-driver-595-71-05/376418 ; 5.1-era report "PhysX GPU not working" [S]; 6.0.1 build-failure thread [S].
- **x86 requirements for reference:** min RTX 4080 16 GB; GPUs without RT cores (A100/H100) unsupported [V]. **B300 has no RT cores either [U], so the Slurm cluster is no use for Isaac Sim rendering.** Use it for training only.
- **SO-101 example:** Classmethod ran SO-ARM101 reach RL on Spark (Isaac Sim 5.1 source build + Isaac Lab, `isaac_so_arm101`, ~3,500 steps/s, 9 min) [S] https://dev.classmethod.jp/en/articles/dgx-spark-isaac-sim-so-arm101/.

### B2. Isaac Lab

- **What:** robot-learning framework on Isaac Sim (RL, imitation learning, teleop, Mimic data generation). **3.0.0** is the current release; Python 3.12, CUDA 13 torch, Newton physics option [V].
- Spark officially listed. Unsupported on Spark: SkillGen, XR teleop, livestream, Cosmos Transfer1, RLinf; `optix` extra not on ARM [V].
- SO-101 assets: `isaac_so_arm101` community package; LeIsaac (below); NVIDIA's course; Isaac Lab docs list an "SO-101 keyboard typing" tutorial [S].

### B3. Isaac Lab Mimic / SkillGen (synthetic demo multiplication)

- **Mimic (MimicGen):** take ~10 human demos, annotate subtask boundaries (each tied to an object frame), then generate hundreds or thousands of new demos by transforming segments to new object poses and replaying them in sim. Only successful ones are kept [V] https://isaac-sim.github.io/IsaacLab/main/source/features/imitation-learning/teleop_imitation.html. Linux only. Needs end-effector (IK) actions.
- **SkillGen:** Mimic plus cuRobo motion planning between skill segments; needs manual start/end annotation; official example is Franka cube stacking [V] https://isaac-sim.github.io/IsaacLab/main/source/features/imitation-learning/skillgen.html. **Not supported on Spark** [V].
- **SO-101:** LeIsaac ships a **MimicGen workflow for `LeIsaac-SO101-LiftCube-Mimic-v0`**: convert joint actions to IK (`eef_action_process.py --to_ik`), annotate (`--auto` possible), `generate_dataset.py`, convert back `--to_joint` [S] https://lightwheelai.github.io/leisaac/docs/features/mimicgen_env. Caveat [U]: the SO-101's 5-DoF arm makes IK-based segment transforms less robust than on 7-DoF Franka. Expect a lower generation success rate.
- **GR00T-Mimic blueprint:** NVIDIA's packaged Mimic workflow (originally humanoid/Franka; XR teleop → Mimic → augmentation). For SO-101 use the LeIsaac/Isaac Lab path instead [U].

### B4. LeIsaac (LightwheelAI)

- **What:** SO-101 tasks in Isaac Lab, teleop with the **real SO-101 leader arm** (plus keyboard, gamepad, LeKiwi, remote teleop), HDF5 → LeRobot conversion **or direct LeRobot recorder** (2026-01), state-machine `datagen` module (2026-03), MimicGen env, GR00T N1.5/N1.6 fine-tune and inference, Cosmos video-to-action tutorial (2026-01) [V] https://github.com/LightwheelAI/leisaac. Apache-2.0, v0.4.0, ~760 stars.
- **EnvHub:** official LeRobot imitation-learning sim playground since 2025-11. Tasks: `so101_pick_orange`, `so101_lift_cube`, `so101_clean_toytable`, `bi_so101_fold_cloth`, loaded via `make_env("LightwheelAI/leisaac_env:envs/so101_pick_orange.py", trust_remote_code=True)` [V] https://huggingface.co/docs/lerobot/envhub_leisaac.
- **Versions (gap):** docs pin Isaac Sim 5.1 / Isaac Lab 2.3.0 / Python 3.11 / torch 2.7 cu128 / **lerobot==0.4.1** / numpy 1.26 [V] https://lightwheelai.github.io/leisaac/docs/getting_started/installation. **Not compatible as documented** with LeRobot 0.7 (Python ≥3.12, CUDA 13 torch) or with aarch64. Also note the 0.7 breaking change: EnvHub `make_env` now called without `cfg` [V, release notes].
- **Recommendation:** run LeIsaac in its **own env**: x86 RTX box, NVIDIA Brev cloud (documented), or try Spark with Isaac Sim 5.1 aarch64 + cu130 torch [U]. Export datasets, then train in the LeRobot 0.7 env. Check that the dataset version (v3.0) loads in 0.7 [U].
- Tutorials: Seeed wiki "Simulate SO-ARM101 by LeIsaac" https://wiki.seeedstudio.com/simulate_soarm101_by_leisaac/ [S].

### B5. Isaac Lab Arena / LeRobot EnvHub

- **What:** GPU-parallel policy **evaluation** framework on Isaac Lab. Integrated into EnvHub (`--env.type=isaaclab_arena --env.hub_path=nvidia/isaaclab-arena-envs`) [V] https://huggingface.co/blog/nvidia/generalist-robotpolicy-eval-isaaclab-arena-lerobot ; docs `envhub_isaaclab_arena.mdx` (pins Isaac Sim 5.1).
- Tasks are **humanoid (GR1, G1, Galileo)**: microwave, loco-manipulation. Reference policies: `nvidia/pi05-arena-gr1-microwave`, `nvidia/smolvla-arena-gr1-microwave`. **No SO-101 tasks** [V]. LeRobot 0.7 also adds an NVIDIA RoboLab benchmark on Isaac Lab [V, release notes].
- Relevance for SO-101 hobbyists: low (mention only).

### B6. Isaac Teleop (new, 2026)

- NVIDIA multi-device teleop framework; LeRobot example `examples/isaac_teleop_to_so101/` with **XR controller** or **SO-101 leader arm**; `isaacteleop` on PyPI (Linux). On aarch64/Spark use `retargeters-lite` [V] (docs `isaac_teleop.mdx`; HF blog 2026-07-07 https://huggingface.co/blog/nvidia/nvidia-isaac-teleop-and-gr00t17-in-lerobot).
- NVIDIA's own Isaac Teleop SO-101 page lists "export sim demos to LeRobot format", GR00T N1.7 training and sim-to-real as **pending** [S] https://nvidia.github.io/IsaacTeleop/release/1.4.x/getting_started/lerobot/index.html. For a leader-arm owner it adds little over `lerobot-record`, except the VR option.

### B7. NVIDIA Cosmos (Predict 2.5, Transfer 2.5, Reason 2, Cosmos 3)

- **Predict 2.5** (video world model: text/image/video → future video). 2B runs on Spark (27.7 GB, ~32 min per 93-frame 720p clip); 14B froze Spark (3 tries) [S] https://dev.classmethod.jp/en/articles/dgx-spark-cosmos-world-model/. Needs `--extra=cu130` on Spark.
- **Transfer 2.5** (video-to-video with control maps edge/depth/seg/blur, i.e. relight/retexture real or sim episodes, sim2real). 2B only; robot multiview control checkpoints; Blackwell + ARM inference support added 2025-11-25. **Repo in limited maintenance since Cosmos 3 launch (2026-06-01)** [V] https://github.com/nvidia-cosmos/cosmos-transfer2.5. Spark test: OOM at 65.4 GB and the system hung [S]. Use the B300 cluster.
- **Reason 2** (physical-reasoning VLM, used to filter/caption generated videos). 8B runs on Spark (18.1 GB, eager attention, no FlashAttention on sm_121) [S]. GR00T N1.7 uses Cosmos-Reason2-2B as its backbone [V, LeRobot source].
- **Cosmos 3** (released 2026-05-31/06-01): mixture-of-transformers "omnimodel" (reasoner + generator); Nano 16B, Super 64B, Edge ~4.6B. Does VLM, world model (incl. **video transfer with edge/blur/depth/seg controls**), action/inverse-dynamics post-training [V/S] https://developer.nvidia.com/blog/develop-physical-ai-reasoning-world-and-action-models-with-nvidia-cosmos-3 ; https://nvidia.github.io/cosmos-framework/skills/cosmos3-inference-transfer/SKILL.md. In LeRobot 0.7 as policies `cosmos3_nano` / `cosmos3_edge` (world-action model): Edge LoRA ~21 GB, Edge full FT ~47 GB, Nano LoRA ~64 GB, Nano full FT needs 4+ × 80 GB [V, `docs/source/cosmos3.mdx`].
- **SO-101 examples:** NVIDIA course Strategy 3 augments SO-101 sim episodes with Cosmos (edge 1.0 / depth 0.2 / seg 0.3 / vis 0.1 control weights; datasets "75 sim + 7 Cosmos", "75 sim + 70 Cosmos"; no quantitative result published) [V] https://docs.nvidia.com/learning/physical-ai/sim-to-real-so-101/latest/14-strategy3-cosmos.html. Community model `Isk5434/pi05_so101_expert_cosmos70_exp03_gate` [S].
- **Maturity for hobbyists:** research-grade. Long generation times, large memory, licence acceptance (NVIDIA Open Model License), guardrails. Biggest realistic win: **visual augmentation of existing episodes** (lighting/background variation) on the cluster.

### B8. GR00T-Dreams / DreamGen (neural trajectories)

- **Pipeline:** post-train a video world model on your robot's teleop data, generate "dream" videos from new prompts and initial frames, filter with Cosmos Reason, label actions with an **inverse dynamics model (IDM)** to get "neural trajectories", then train the policy [V] https://developer.nvidia.com/blog/enhance-robot-learning-with-synthetic-trajectory-data-generated-by-world-foundation-models ; repo https://github.com/NVIDIA/GR00T-Dreams.
- Repo embodiments: franka, gr1, **so100**, robocasa. Uses **Cosmos-Predict2** (14B example), outputs LeRobot format, fine-tunes GR00T **N1**. IDM training for new embodiments is possible from a few ground-truth trajectories [V]. NVIDIA claims N1.5 synthetic data was made in 36 h vs ~3 months manual [S, vendor claim].
- **SO-101 path:** LeIsaac × Cosmos tutorial: LeIsaac demos, post-train **Cosmos-Predict2.5**, GR00T-Dreams IDM, synthetic LeRobot dataset replayable in LeIsaac; use h264 not AV1 [S] https://lightwheelai.github.io/leisaac/docs/tutorials/cosmos_tutorial. Note LeRobot 0.7 records **AV1 (libsvtav1) by default** [V], so re-encode or set `--dataset.rgb_encoder.vcodec=h264` for Cosmos/IDM pipelines.
- **Hardware:** Predict post-training needs multi-GPU 80 GB-class nodes [U], so the cluster. Not Spark (except 2B inference).
- **Maturity:** research code; repo appears not updated for N1.7/Cosmos 3 [U].

### B9. GR00T N1.5 / N1.6 / N1.7 and the LeRobot `groot` policy

- **LeRobot 0.7.0 `groot` = GR00T N1.7 only** (`nvidia/GR00T-N1.7-3B`, Cosmos-Reason2-2B / Qwen3-VL backbone). **N1.5 removed** (last supported `lerobot==0.5.1`). **N1.6 never in LeRobot**; use NVIDIA's `Isaac-GR00T` repo n1.6 branch [V, `policies/groot/README.md`].
- SO-101: `--policy.type=groot`, `embodiment_tag=new_embodiment` ("used for the SO-101 robot") [V, docs `groot.mdx`]. HF blog recipe: `nvidia/GR00T-N1.7-3B`, 20k steps, batch 64, tested on RTX 6000 Pro; **DGX Spark: install torch 2.11.0 cu130 and set `UV_NO_SYNC=1`** [V] https://huggingface.co/blog/nvidia/nvidia-isaac-teleop-and-gr00t17-in-lerobot. `decord` dependency skipped on aarch64 [V].
- Isaac-GR00T repo: inference 16 GB+ (lists **DGX Spark**, Thor, Orin, RTX 4090); fine-tuning 40 GB+ recommended (H100/L40/RTX PRO 6000); dedicated Spark install scripts, CUDA 13.0; ~40 Hz inference with TensorRT on RTX PRO 6000, 28 Hz on Thor [V] https://github.com/NVIDIA/Isaac-GR00T. Repo example is SO-100 (`examples/SO100`).
- N1.6 SO-101 tutorials: Seeed wiki (>48 GB VRAM for fine-tune, v3→v2 conversion, camera keys `front`/`wrist`) https://wiki.seeedstudio.com/fine_tune_gr00t_n1.6_for_lerobot_so_arm_and_deploy_on_agx_orin/ ; NVIDIA sim-to-real SO-101 course (N1.6, Isaac Sim 5.1, Isaac Lab 2.3.0, LeRobot 0.4.3, Ada/Blackwell RTX, Docker; 24 GB+ for fine-tune, 2–8 h) [V] https://docs.nvidia.com/learning/physical-ai/sim-to-real-so-101/latest/06-get-the-code.html.
- **Verdict:** inference on Spark is fine. LoRA/short fine-tunes on Spark are feasible but slow [U]. Full fine-tunes go on B300. For a hobby SO-101, GR00T N1.7 is a peer of SmolVLA/pi0.5, with no proven SO-101 advantage [U].

### B10. Recommended adoption order (hobby / prosumer, one Spark + cluster access)

| # | Step | Where | Effort (est. [U]) | Payoff |
|---|---|---|---|---|
| 0 | Nail real-world basics: 2–3 cams, lighting, 50 good episodes, ACT then SmolVLA/pi0.5 | Spark | 1–2 weekends | Highest |
| 1 | **GR00T N1.7 via `groot`** on the same real dataset (no sim) | Spark inference; cluster or Spark-LoRA training | 0.5–1 day | Another strong baseline, same data |
| 2 | **Cheap augmentation** already in LeRobot (image transforms, which actually work since 0.7) | Spark | hours | Lighting robustness |
| 3 | **LeIsaac** in sim: teleop the sim with the real leader, record LeRobot data, train/eval in sim | x86 RTX or Brev (Spark = experimental) | 2–5 days (env pinning pain) | Learn sim; free resets |
| 4 | **Isaac Lab Mimic via LeIsaac** (LiftCube-Mimic): 10 demos → hundreds | same as 3 | 2–4 days per task (annotation, IK) | 10–50× demo multiplication *in sim* |
| 5 | Sim+real **co-training** (NVIDIA course Strategy 2) | cluster for training | 1 week incl. digital-twin tuning | Real gains need a good twin |
| 6 | **Cosmos visual augmentation** (Transfer 2.5 / Cosmos 3 transfer) of real/sim episodes | B300 cluster only | 1–2 weeks first time | Lighting/background robustness |
| 7 | **GR00T-Dreams / Cosmos video-to-action** (neural trajectories) | B300 cluster | weeks, research-grade | Speculative for SO-101 |
| – | SkillGen, Isaac Lab Arena, Isaac Teleop XR | skip / mention only | – | Not Spark-supported or not SO-101 |

Key reality check: steps 3–7 need a **digital twin that matches the real cell** (camera pose/FOV, lighting, object assets, SO-101 gripper physics). NVIDIA's course spends a whole module on the actuation gap (SAGE/GapONet). For hobbyists, 50–100 real teleop episodes is often still the faster route to a working policy. Sim/Mimic pays off when you want many task variants or object-pose diversity.

---

## Open items to verify hands-on

1. `pip install lerobot==0.7.0` + `pyrealsense2==2.59.2` (cp312 aarch64) on DGX OS: does `lerobot-find-cameras realsense` work?
2. DGX OS version with the xHCI fix: soak test 3 UVC cams + 2 Feetech buses for 30+ min.
3. Does a recorded `*_depth` feature break ACT/SmolVLA training input features in 0.7?
4. LeIsaac on Spark (Isaac Sim 5.1 aarch64 or port to 6.2/Isaac Lab 3.0).
5. (resolved) RealSense CLI type is `intelrealsense` [V].
