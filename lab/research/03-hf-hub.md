# Hugging Face Hub analysis: vicshi97 (YouTube @walnut_sensei)

Source: HF Hub HTTP API and raw files, fetched 2026-11-29. Only small JSON/MD/parquet-metadata files were read; no weights or videos were downloaded.
Raw copies were downloaded to a local scratch folder and are not kept in the repository.

## Profile

- User `vicshi97`, display name "Weike", account created 2024-12-21, not Pro, no orgs, no Spaces, no collections.
- **16 public model repos, 2 public datasets.** Ten more datasets that the models reference exist but are **private** (the API returns 401): `sock-grab`, `sock-grab2`, `sock-grab3`, `sock-grab4`, `sock-grab4.2`, `sock-grab5`, `sock-grab5.1`, `sock-garbage-merged1.0`, `sock-garbage-merged_2.0`, `sock-garbage-merged_2.0_yolo`.
- Model cards are the auto-generated LeRobot templates. There are no evaluation results, no demo GIFs and no notes. Facts about the private datasets below come from the "Training Dataset" block that LeRobot 0.5+/0.6 writes into each card.
- Training ran on **Windows** (paths like `outputs\\pi05_training\\...`) and on **one GPU**: `parallelism` is dp=1, there is no gradient accumulation, and `accelerator.mixed_precision` is "no".
- W&B logging is enabled on every run (project `lerobot`, entity null, so no public URL can be derived). Run IDs are listed in the tables below.

## Timeline (iteration loop)

| Date (created) | Repo | Kind | Dataset / size | Purpose / change |
|---|---|---|---|---|
| 2026-03-09 | my_policy | ACT | sock-grab (private) | First ACT run, 100k steps, resumed from the 20k checkpoint |
| 2026-03-14 | act_policy_sock-grab2 | ACT | sock-grab2 | Re-recorded data, same recipe |
| 2026-03-15 | act_policy_sock-grab3 | ACT | sock-grab3 | Next data iteration (daily cadence) |
| 2026-03-16 | act_policy_sock-grab4 | ACT | sock-grab4 | " |
| 2026-03-17 | act_policy_sock-grab4.1 | ACT | sock-grab4 (same data) | Retrain on the same data, identical config (seed/variance check or code change) |
| 2026-03-18 | act_policy_sock-grab4.2 | ACT | sock-grab4.2 | Patched/extended v4 data |
| (gap of about 7 weeks) | | | | |
| 2026-05-11 | act_policy_sock-grab5 | ACT | sock-grab5 | New data round |
| 2026-05-18 | act_policy_sock-grab5.1 | ACT | sock-grab5.1 | Resumed from the 80k checkpoint. **Last ACT model** |
| 2026-05-19 | pi05_policy_sock-grab5.1 | pi0.5 | sock-grab5.1 | **Switch to pi0.5**: same data, 5k steps, action expert only |
| 2026-06-01 | pi05_policy_sock-grab5.1_20k | pi0.5 | sock-grab5.1 | Longer run, 20k steps |
| 2026-07-16 | pi05_policy_sock-garbage-merged1.0_30k | pi0.5 | merged1.0: **131 ep / 87,407 frames**, 2 tasks, cams front+base, LeRobot 0.5.2 | **Garbage task added**, multi-task merge, 30k steps |
| 2026-10-07 | pi05_policy_sock-garbage-merged_2.0_20k | pi0.5 | merged_2.0: **200 ep / 93,144 frames**, cams base+wrist, LeRobot 0.6.2 | Data re-recorded with new task strings; QUANTILES normalization |
| 2026-10-12 | pi05_policy_sock-garbage-merged_2.0_yolo_20k | pi0.5 + YOLO | merged_2.0_yolo (same 200 ep, boxes burned into base cam) | **YOLO target box** introduced. YOLO weights added 10-13, box thickness pinned to 6 px on 10-18 |
| 2026-10-14 | pi05_policy_sock-garbage-merged_2.0_lora_10k | pi0.5 LoRA | merged_2.0 | **LoRA** (r=32) instead of expert-only, 10k steps, lr 2.5e-4 |
| 2026-10-18 04:10 | dataset sock-garbage-merged_3.0 | data | **260 ep / 111,830 frames** (public) | merged_2.0 plus 60 new episodes (likely corrections/DAgger, see below) |
| 2026-10-18 05:56 | dataset sock-garbage-merged_3.0_yolo | data | same 260 ep, base cam re-rendered with boxes (HEVC) | YOLO variant |
| 2026-10-18 | pi05_policy_sock-garbage-merged_3.0_yolo_20k | pi0.5 + YOLO | merged_3.0_yolo | Expert-only plus YOLO, box 12 px, conf 0.5, new YOLO weights "final5_s1" |
| 2026-10-20 | pi05_policy_sock-garbage-merged_3.0_yolo_lora_10k | pi0.5 LoRA + YOLO | merged_3.0_yolo | **Latest model**: LoRA plus YOLO; reuses the YOLO weights of the 3.0_yolo_20k repo. Most downloaded (42) |

Pattern: during the ACT phase in March he recorded a new dataset and trained ACT almost every day. During the pi0.5 phase each data version is used for an A/B matrix of {expert-only 20k, +YOLO, LoRA 10k}. The 2.0 to 3.0 step adds a modest set of extra episodes, which looks like DAgger-style correction data folded into the merge.

## Models: ACT phase (8 repos, all identical recipe)

All 8 ACT `train_config.json` files are identical except dataset, resume flag and W&B ID:
- `policy.type=act`, trained from scratch with a ResNet18 backbone (ImageNet1K_V1 weights), dim_model 512, 4 encoder / 1 decoder layers, VAE on (latent 32, kl_weight 10), dropout 0.1.
- **chunk_size 100, n_action_steps 100, temporal_ensemble_coeff null** (no temporal ensembling: the whole chunk executes open-loop).
- steps **100,000**, batch **8**, AdamW lr **1e-5** (backbone 1e-5), weight decay 1e-4, no scheduler, seed 1000, save_freq 20k, num_workers 4.
- Normalization MEAN_STD for visual, state and action. Image augmentation **disabled**. No AMP.
- Inputs: `observation.state` (6), `observation.images.front` 3x480x640, `observation.images.base` 3x480x640. Output: action (6).
- weights 206.7 MB each.
- W&B runs: 0uvl22rk (my_policy), 849yg6xv (2), a9xkfg2m (3), 7nzmuuzm (4), 0w01hqmb (4.1), rjb9jjf5 (4.2), em0n4z7o (5), 0fwvmal6 (5.1).
- `my_policy` and `act_policy_sock-grab5.1` have resume=true (their pretrained_path points to the local 020000 and 080000 checkpoints), so those runs were interrupted and restarted.

## Models: pi0.5 phase (8 repos)

Common to all pi0.5 runs:
- `policy.type=pi05`, base `lerobot/pi05_base` (PaliGemma gemma_2b plus action expert gemma_300m).
- chunk_size **50**, n_action_steps **50**, num_inference_steps 10 (flow matching), image_resolution 224x224, tokenizer_max_length 200.
- max_state_dim and max_action_dim 32; dtype **bfloat16**; **gradient_checkpointing true**; compile off.
- **rtc_config null and rtc_training_max_delay 0** (no Real-Time Chunking). use_relative_actions false. No temporal ensembling (pi05 does not support it).
- batch **16**, seed 1000, AdamW betas (0.9, 0.95), wd 0.01, grad clip 1.0.
- Scheduler cosine_decay_with_warmup: warmup 1000, decay_steps **30000** (left at the default even for 10k/20k runs).
- Image augmentation disabled; EMA off.
- Camera rename: `front` mapped to `wrist_0_rgb` (sock-grab5.1 and merged1.0), later `wrist` mapped to `wrist_0_rgb`, and `base` to `base_0_rgb`. This suggests the camera called "front" in the ACT-era datasets was the wrist camera.
- Full checkpoints are about 8.5 GB (7.47 GB for the first 5k run). LoRA adapters are 221 MB.

| Repo | Steps | LR peak / end | Trainable | Norm (state/action) | YOLO | W&B |
|---|---|---|---|---|---|---|
| pi05_policy_sock-grab5.1 | 5k | 2.5e-5 / 2.5e-6 | `train_expert_only=true` (VLM and vision frozen; action expert and projections trained) | MEAN_STD | no | 5aez6hl4 |
| pi05_policy_sock-grab5.1_20k | 20k | same | expert only | MEAN_STD | no | 9jcd02lh |
| pi05_..._merged1.0_30k | 30k (save every 5k) | same | expert only | MEAN_STD | no | ul9uey7i |
| pi05_..._merged_2.0_20k | 20k | same | expert only | **QUANTILES** | no | a5f439pn |
| pi05_..._merged_2.0_yolo_20k | 20k | same | expert only | QUANTILES | conf 0.25, thickness 6 | 8m18t7qh |
| pi05_..._merged_2.0_lora_10k | 10k (save every 500, resumed) | **2.5e-4 / 2.5e-5** | **LoRA** | QUANTILES | no | 9ug0d08x |
| pi05_..._merged_3.0_yolo_20k | 20k | 2.5e-5 | expert only | QUANTILES | conf 0.5, thickness 12 | 6q0adfxj |
| pi05_..._merged_3.0_yolo_lora_10k | 10k (save every 500, resumed) | 2.5e-4 | LoRA | QUANTILES | conf 0.5, thickness 12 | 57m76awr |

**LoRA / PEFT config** (identical in both LoRA repos; `adapter_config.json`, peft 0.21.0):
- method LORA, **r=32, lora_alpha=32**, dropout 0, no DoRA or rsLoRA, bias none.
- target_modules regex: `.+\.(language_model|gemma_expert)\..+\.(self_attn\.(q|k|v|o)_proj|mlp\.(gate|up|down)_proj)`. That covers the attention and MLP projections of **both the PaliGemma language model and the action expert**.
- The SigLIP vision tower is not targeted, so it is effectively frozen, even though `freeze_vision_encoder=false`.
- `modules_to_save` / full training: `action_in_proj`, `action_out_proj`, `time_mlp_in`, `time_mlp_out`.
- `train_expert_only=false` in the LoRA runs. LR is 10x the expert-only runs.

Scheduler note: decay_steps 30000 with steps 10k/20k means the cosine never completes. At 20k the LR is roughly 8.5e-6; at 10k in the LoRA runs it is about 2e-4. This holds unless the LeRobot version auto-rescales the schedule.

Custom code: the configs contain fields that are not in a vanilla LeRobot install. Examples: `yolo_model`, `yolo_camera_key`, `yolo_conf`, `use_visual_memory`, `use_proprioceptive_memory`, `memory_frames=6`, `memory_stride=30`, `memory_temporal_attention_every=4`, and a preprocessor step `pi05_yolo_target_box_processor_step`. So he runs a **modified LeRobot fork** (cards report LeRobot 0.5.2, then 0.6.2). The visual/proprioceptive memory options exist in the fork but are **off** in every published model.

## YOLO target box

- Weights: `yolo/best.pt` stored inside the policy repos.
  - `pi05_policy_sock-garbage-merged_2.0_yolo_20k/yolo/best.pt` (5.50 MB). Commit message: "Add YOLO target detector (yolo11n, sock/garbage)", 2026-10-13.
  - `pi05_policy_sock-garbage-merged_3.0_yolo_20k/yolo/best.pt` (5.50 MB). Commit message: "Add YOLO11n target box model (final5_s1)", 2026-10-18.
  - The 3.0 LoRA model references the 3.0_yolo_20k weights by hub path.
- **YOLO11n**, 2 classes (sock, garbage).
- Preprocessor step config: `model_path`, `camera_key=observation.images.base_0_rgb`, `conf` (0.25 for v2, 0.5 for v3), `thickness` (6 px for v2, 12 px for v3), `task_key=task`.
  - Reading of `task_key`: the step reads the language task to pick which class to box. This is my inference.
  - It draws a box on the **base (overhead/third-person) camera only**, before normalization and tokenization.
- Training side: `yolo_model` is null in the train configs. The boxes are **pre-rendered into the dataset videos** instead: the `_yolo` dataset has identical data parquet, stats, episodes metadata and wrist videos, but re-encoded base-camera videos (HEVC instead of AV1). The detector only runs live at inference.
- The commit "Pin YOLO box thickness to 6 px (as trained)" (2026-10-18) shows he hit a train/inference mismatch in box rendering and fixed it.

## Datasets

### Public: `sock-garbage-merged_3.0` and `sock-garbage-merged_3.0_yolo` (both 2026-10-18)

- codebase_version **v3.0**, robot_type **so_follower**, **fps 30**, 260 episodes, 111,830 frames (about 62 min), 2 tasks, single train split.
- Cameras: `observation.images.base` and `observation.images.wrist`, both 640x480 at 30 fps. Codecs: AV1 (crf 30, g 2, preset 12) in the plain dataset; the base camera is HEVC in `_yolo`.
- Data: about 4.9 MB parquet. Video: about 2.2 GB total (6 files per camera).
- state and action: 6-D (`shoulder_pan, shoulder_lift, elbow_flex, wrist_flex, wrist_roll, gripper` .pos).
  - Ranges: shoulder_lift about +/-105, wrist_roll -123 to 127, gripper 0 to 75. Values beyond +/-100 suggest the arm was calibrated in **degrees** mode.
- Tasks: `"pick up the garbage and put it in the basket"` (idx 0) and `"pick up the sock and put it in the container"` (idx 1).
- Episode layout (from `meta/episodes`):
  - ep 0-119: garbage, 120 episodes, mean 408 frames (13.6 s)
  - ep 120-239: sock, 120 episodes, mean 471 frames
  - ep 240-249: garbage, 10 episodes, mean 326 frames, several very short (141-200 frames)
  - ep 250-259: sock, 10 episodes, mean 308 frames, several 114-181 frames
- **merged_2.0 is exactly the first 100 garbage + first 100 sock episodes**: their lengths sum to exactly 93,144 frames, the frame count in the 2.0 model cards.
- So 3.0 = 2.0 plus 20 garbage (ep 100-119) plus 20 sock (ep 220-239), which are uniform ~300-frame episodes, plus two 10-episode blocks with many short episodes.
- The short tail blocks look like **intervention/recovery (DAgger-style) episodes** merged into the main dataset. There is **no separate public DAgger dataset**, and there are no intervention flags or extra columns in the schema. Labelling these blocks as DAgger is an inference.
- Overall: garbage 130 episodes (52,263 frames), sock 130 episodes (59,567 frames). Balanced.

### Private (known only via model cards)

- `sock-garbage-merged1.0`: 131 episodes, 87,407 frames (mean about 667 frames, 22 s per episode), 30 fps, cameras `front` + `base`, recorded with LeRobot 0.5.2. Tasks: "Grab the sock and drop in the basket" and "Grab the garbage and drop in the basket". The task wording differs from 2.0, so 2.0 was a **fresh re-recording**, not an extension.
- `sock-garbage-merged_2.0` and `_2.0_yolo`: 200 episodes, 93,144 frames, base + wrist, LeRobot 0.6.2.
- `sock-grab` through `sock-grab5.1`: sizes unknown (the older card template has no dataset block). Cameras `front` + `base` at 640x480.

## What is not there

- No temporal ensembling, no RTC, no image augmentation, no EMA, no relative actions and no multi-GPU in any published run.
- No eval numbers in any card.
- No public W&B links (only run IDs).
- No separate DAgger or intervention datasets.
