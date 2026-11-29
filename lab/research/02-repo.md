# 02 – Repository analysis: WeikeShi0730/lerobot-on-tracks

Analysed 2026-11-29. Clone: a local scratch folder (read only, nothing installed or executed).
Supplementary evidence: the author's public Hugging Face artifacts (`vicshi97/*` models and datasets). Their
`train_config.json`, `policy_preprocessor.json`, `adapter_config.json` and `meta/info.json` were downloaded as data to a local scratch folder.
These files hold the exact training hyperparameters, which the GitHub repo itself does not contain.

---

## 1. What the repo is

- On GitHub it is **not marked as a fork** (`fork: false`, no parent, 9 stars, created 2026-02-27, last push 2026-11-15, default branch `master`).
  It is a full copy of `huggingface/lerobot` history with the author's commits on top. Upstream was merged once via PR #2 "Update upstream".
- **Merge base with upstream:** `8c920c42` (2026-10-03, "chore(ci): increase timeout and max-turns claude action (#4841)").
  `pyproject.toml` still says **`version = "0.6.2"`**. It is pre-0.7.0 `main`, but it already contains everything 0.7 is known for
  (the `lerobot-rollout` strategies base/sentry/highlight/**dagger**/episodic, the `--inference.type=rtc` engine, PEFT, trained-RTC `rtc_training_max_delay`, Foxglove).
  Upstream `main` is now at 0.7.1 (`d490e472`). `0.7.0` was bumped in `410c095e`, after the fork's merge base.
- **Fork delta:** 74 non-merge commits by the author (2026-02-13 → 2026-11-01), across 57 files (+9.9k/−0.2k).
  Most of the line count is Isaac Sim USD assets and standalone TCP scripts. The library changes are small (see §2).
- Branches: only `master` plus a dependabot branch. Issues: none, only 7 PRs (5 are dependabot; #1 "add remote follower arm for rollout" and #2 "Update upstream" use the empty template body).
- The README adds only a **bill of materials** for the tracked robot: Raspberry Pi 5 8 GB, 2 UVC USB cameras, an L298N driving two 37 mm 12 V 100 RPM geared motors, a 3S LiPo, and a power bank for the Pi and arm.
- Commit history in phases:
  - Feb–Mar: Xbox gamepad teleop (local, then a Windows client with a Pi server), cameras, and dataset recording on the Pi.
  - Mar–May: a custom TCP inference client/server, ACT, and chunk size and temporal ensembling flags.
  - May–Jul: pi0.5 and the train-speed fix (`b3fd256d`), direct inference, the Isaac Sim twin, and the phone teleop fix.
  - Jul: `remote_tcp_follower` Robot so the upstream `lerobot-rollout` can be used.
  - Oct: EMA smoothing, TCP_NODELAY, CUDA wheels on Windows, YOLO target box, drop_last.
  - Nov: gamepad driving of the base during rollout.
  Commits since October carry `Co-Authored-By: Claude`.

### Fork diff in library code (vs `8c920c42`)
| File | Change |
|---|---|
| `src/lerobot/policies/pi05/modeling_pi05.py` | Makes `train_expert_only` fast: no autograd, no checkpointing and a bf16 vision tower for the frozen VLM (§4.3) |
| `src/lerobot/policies/pi05/processor_pi05.py` | New `YoloTargetBoxProcessorStep` (§5) |
| `src/lerobot/policies/pi05/configuration_pi05.py:56-61` | `yolo_model`, `yolo_camera_key="observation.images.base"`, `yolo_conf=0.5` |
| `src/lerobot/utils/action_interpolator.py:54-67,141-144` + `rollout/configs.py:318,353` + `rollout/strategies/core.py` | `--action_smoothing_alpha` EMA filter (§2.3) |
| `src/lerobot/robots/remote_tcp_follower/*` | New Robot type that talks to the Pi over JSON/TCP (§2.5) |
| `src/lerobot/scripts/lerobot_train.py:398` | `drop_last=False → True` in the training DataLoader |
| `src/lerobot/configs/policies.py` | `pretrained_path: Path → str`, so Hub ids and Windows paths parse |
| `src/lerobot/scripts/lerobot_{gamepad_control,gamepad_control_client,gamepad_control_server,inference_client,inference_server,inference_direct}.py` | Standalone teleop, recording and inference tools (§2.4, §3, §7) |
| `src/lerobot/teleoperators/phone/teleop_phone.py`, `examples/phone_to_so100/*` | iOS HEBI B1/B2 enable-button fix, debug prints, 2 cameras |
| `examples/yolo_target/{autolabel,bake_boxes,check_boxes,add_yolo_step}.py` | YOLO dataset and label pipeline (§5) |
| `hardware/esp32_l298n_motor_bridge/*.ino` | Optional ESP32 USB-serial bridge for the track motors (`"M <m1> <m2>\n"`) |
| `examples/isaac_sim/*`, `isaac_assets/*` | Isaac Sim digital twin of the tracked base and SO-101 |

**No changes** to `robots/so_follower/*`, `motors/feetech/*`, ACT, the RTC modules or the DAgger strategy. The DAgger and RTC used are upstream's.

---

## 2. Motion smoothing

### 2.1 Servo / STS3215 settings: unchanged
The fork does not touch PID, acceleration or torque. The upstream defaults apply:
- `robots/so_follower/config_so_follower.py:45-47`: `position_p_coefficient=16`, `i=0`, `d=32`. These are lower than the Feetech factory P=32, which reduces shakiness.
- `so_follower.py:183-195`: writes P/I/D to every motor. Gripper only: `Max_Torque_Limit=500`, `Protection_Current=250`, `Overload_Torque=25`.
- `motors/feetech/feetech.py:209-217` `configure_motors()`: `Return_Delay_Time=0`, `Maximum_Acceleration=254`, `Acceleration=254` (maximum, so the servo does no ramping of its own).
- `max_relative_target` is left at `None`. No `Goal_Speed` is written anywhere.
Smoothness therefore comes entirely from the software side.

### 2.2 Chunk size / n_action_steps / temporal ensembling
Training (from the HF `train_config.json` files):
- **ACT:** `chunk_size=100`, `n_action_steps=100`, `temporal_ensemble_coeff=null` (defaults).
- **pi0.5:** `chunk_size=50`, `n_action_steps=50`, `num_inference_steps=10`, `rtc_training_max_delay=0`, `rtc_config=null`. Trained RTC was **not** used.

Inference overrides live in the custom client, `scripts/lerobot_inference_client.py:170-218` (`PolicyRunner.__init__`):
```python
if actions_per_chunk is not None: ... cfg.n_action_steps = actions_per_chunk        # --actions-per-chunk
if temporal_ensemble_coeff is not None:
    cfg.temporal_ensemble_coeff = temporal_ensemble_coeff                          # --temporal-ensemble-coeff (0.01 = ACT default)
    cfg.n_action_steps = 1
```
- The loop (`:457-590`) runs synchronously: it fetches the obs only when `step % n_action_steps == 0` and otherwise pops ACT's queue. It uses an absolute wall-clock scheduler (`next_step_t += control_dt`), default `--fps 30`, and `predict_action(..., use_amp=cuda)`.
- `scripts/lerobot_inference_direct.py` (commit "add temporal ensemble direct inference on edge") is the same `PolicyRunner` with the robot connected locally (draccus config, `--temporal_ensemble_coeff`, `--actions_per_chunk`, `precise_sleep`). It is meant to run ACT with temporal ensembling directly on the Pi.

### 2.3 EMA filter on every command: the fork's only new smoothing code
`utils/action_interpolator.py:138-144`:
```python
action = self._buffer[self._idx]
if self.smoothing_alpha < 1.0:
    if self._filtered is not None:
        action = self.smoothing_alpha * action + (1.0 - self.smoothing_alpha) * self._filtered
    self._filtered = action
```
- It is exposed as `lerobot-rollout --action_smoothing_alpha=<0..1]` (`rollout/configs.py:316-318`; the comment says the lag is about (1-a)/a ticks). Default 1.0 means off.
- It is applied after upstream's `--interpolation_multiplier` linear upsampling, so it filters the robot-rate command stream.
- It resets on `reset()`, so there is no carry-over across episodes.
- Unit tests: `tests/policies/rtc/test_action_interpolator.py:600-620`.
- The value the author actually used is not recorded anywhere in the repo.

### 2.4 Interpolation in the teleop/preset paths
Presets ramp linearly at a capped joint speed:
- `lerobot_inference_server.py:233-257`: 75 deg/s at 75 Hz.
- `lerobot_gamepad_control_server.py:297-338`: 50 deg/s at 50 Hz. The interpolated steps are also **recorded** into the dataset, so the data never shows a teleport.

Gamepad deltas:
- `--max-speed 2.0` deg per tick at 30 Hz (about 60 deg/s).
- Dead zone 0.15 with rescaling (`lerobot_gamepad_control_client.py:382,425-429`).
- Clipped to the calibrated joint range (`:267-316,660`).

### 2.5 RTC / async inference
- **There is no own RTC implementation.** RTC means upstream `lerobot-rollout --inference.type=rtc` (`rollout/inference/rtc.py`).
  The config is `rollout/inference/factory.py:68-74` (`queue_threshold=30`) plus `policies/rtc/configuration_rtc.py` (`execution_horizon=10`, `max_guidance_weight=10.0`, `prefix_attention_schedule=LINEAR`, `mode="guided"`).
  In this setup the policy runs on the PC GPU. The fork's contribution is the Robot adapter that lets rollout drive the Pi remotely:
  `robots/remote_tcp_follower/remote_tcp_follower.py` (config in `config_remote_tcp.py:33-49`: `host`, `tcp_port=2222`, `camera_names=["front"]` (must be overridden to `["base","wrist"]`), `image_shape=(480,640,3)`, `manual_motors` for a gamepad driving the tracks during rollout).
- Wire protocol: a 4-byte LE length followed by a JSON payload. Images travel as **base64 JPEG at quality 70** (`lerobot_inference_server.py:383-391,601`).
  Each `get_observation()` is a blocking `full_obs_request` round-trip, and each `send_action()` is fire-and-forget.
  `TCP_NODELAY` is set on both ends (commit `7a13d254`; `remote_tcp_follower.py:136`, `lerobot_inference_server.py:679`).
- Upstream's gRPC `policy_server`/`robot_client` async inference is **not** used. The author built his own TCP split instead.
- Example invocation, reconstructed (the repo has no doc for it):
  `lerobot-rollout --robot.type=remote_tcp_follower --robot.host=<pi> --robot.camera_names='[base,wrist]' --policy.path=vicshi97/pi05_policy_... --inference.type=rtc --task="..." --action_smoothing_alpha=0.x [--interpolation_multiplier=N] [--display_mode=foxglove]`

---

## 3. Teleop

- **Xbox controller (pygame)**, three variants:
  - `lerobot_gamepad_control.py`: local; the arm on the same machine; has a camera window ("SockBot Camera").
  - `lerobot_gamepad_control_client.py` (PC) with `lerobot_gamepad_control_server.py` (Pi): the client sends **absolute joint targets** over TCP.
  The mapping is joint-space only, with **no IK** (`client.py:541-549`):
  - Left stick: pan and lift.
  - Right stick Y: elbow.
  - D-pad Y and X: wrist flex and roll.
  - LT/RT: gripper.
  Mode buttons: RB taps into arm mode, LB into motor (track) mode. A/B/X/Y run presets (`home`, `movement`, `grab`, `drop`; `client.py:257-260`).
  Platform-specific axis and button maps for Linux and Windows are at `:347-380`. Before the first delta, the client requests the arm's real position to stay in sync (`:400-418`).
  `so101_gamepad_control.md` documents the older local version: RB dead-man switch, `--max-speed`, `--frequency`.
- **Leader arm:** there is no fork code for it. The upstream `so101_leader` is used via `lerobot-record`/`lerobot-rollout`.
  The merged 3.0 dataset reports `robot_type: so_follower`, i.e. it was recorded with upstream tools rather than the gamepad server.
  DAgger (upstream) requires `--teleop`, and with an actuated SO-101 leader its smooth handover drives the leader to the follower pose.
- **IK:** only upstream's phone teleop (`examples/phone_to_so100`, placo URDF kinematics, HEBI Mobile I/O app). The fork only fixed the iOS enable button (B1 or B2, `teleop_phone.py`) and added debug output.

---

## 4. Training

### 4.1 ACT (HF `vicshi97/act_policy_sock-grab{2..5.1}`)
- Settings: `steps=100000`, `batch_size=8`, `num_workers=4`, AdamW `lr=1e-5`, `weight_decay=1e-4`, `grad_clip=10`, no scheduler.
- Model: `resnet18` with ImageNet weights, `lr_backbone=1e-5`, `dim_model=512`, 4 encoder layers and 1 decoder layer, VAE with `kl_weight=10`, `dropout=0.1`, `use_amp=false`.
- Run: `save_freq=20000`, `video_backend=pyav`, WandB on.
- Inputs: `observation.state`(6), `observation.images.front` and `observation.images.base` at 3×480×640. Trained on Windows, judging by the `outputs\train\...` paths.

### 4.2 pi0.5 full / expert-only (`pi05_policy_sock-garbage-merged_{2.0,3.0_yolo}_20k`)
```
--policy.type=pi05 --policy.pretrained_path=lerobot/pi05_base
--policy.dtype=bfloat16 --policy.gradient_checkpointing=true
--policy.train_expert_only=true --policy.freeze_vision_encoder=false
--steps=20000 --batch_size=16 --num_workers=4 --save_freq=5000
optimizer AdamW lr=2.5e-5 wd=0.01 betas=(0.9,0.95) clip=1.0
scheduler cosine_decay_with_warmup warmup=1000 decay_steps=30000 decay_lr=2.5e-6   (policy presets)
--rename_map='{"observation.images.base":"observation.images.base_0_rgb","observation.images.wrist":"observation.images.wrist_0_rgb"}'
accelerator.mixed_precision=no, video_backend=torchcodec, image_resolution=224x224, tokenizer_max_length=200
```
The first pi0.5 run (`pi05_policy_sock-grab5.1`) used only 5000 steps at batch 16, with `front` renamed to `wrist_0_rgb`.

### 4.3 pi0.5 LoRA (`..._2.0_lora_10k`, `..._3.0_yolo_lora_10k`)
```
--peft.method_type=LORA --peft.r=32 --peft.lora_alpha=32 (dropout 0, no DoRA)
--peft.target_modules='.+\.(language_model|gemma_expert)\..+\.(self_attn\.(q|k|v|o)_proj|mlp\.(gate|up|down)_proj)'
--peft.full_training_modules='[action_in_proj,action_out_proj,time_mlp_in,time_mlp_out]'
--policy.train_expert_only=false --policy.freeze_vision_encoder=false --policy.dtype=bfloat16 --policy.gradient_checkpointing=true
--steps=10000 --batch_size=16 --save_freq=500, lr=2.5e-4 (10x), decay_lr=2.5e-5, warmup 1000, decay 30000
```
- LoRA goes on both the PaliGemma LM **and** the action expert, covering all attention and MLP projections.
- The vision tower is implicitly frozen because it is not targeted.
- This differs from upstream's default PI0.5 PEFT targets (expert q/v only plus projections; `modeling_pi05.py:1445-1457`).
- Base model: `lerobot/pi05_base`. The repos hold `adapter_model.safetensors` only.

### 4.4 Why 7 days became about 10 hours
The repo states no numbers, but the code explains the gain. Commit `b3fd256d` "fix pi05 training speed when action_expert_only" (`modeling_pi05.py`) applies when `train_expert_only=True`:
1. The PaliGemma (prefix) stream in each layer runs under `torch.no_grad()` with detached inputs and outputs (`compute_layer_complete(..., freeze_prefix)`, lines 173-268, used at 529/539). The final norm of stream 0 is also no-grad (`:551-558`).
2. The image and language embeddings are computed under `no_grad` and are not checkpointed (`:695-701,740-744`).
3. `_apply_checkpoint` only checkpoints when an input actually `requires_grad` (`:647-653`). The extra outer checkpoint around the whole suffix forward is removed (`:847`).
   Upstream recomputed the whole frozen 3B VLM in the backward pass and kept autograd graphs for it.
4. The frozen vision tower stays **bf16** (it is not upcast to fp32) and runs under bf16 autocast in training (`:381-397,428-433,457-462`).

Further contributors:
- LoRA runs use 10k steps instead of 20k.
- YOLO boxes are **baked into the videos offline** so training needs no detector (§5).
- `drop_last=True` avoids a recompile or odd-shaped final batch.

Upstream status: upstream 0.7.1 has a `suppress_prefix_grads` flag in `compute_layer_complete`, but the PI05 path never sets it (it serves the FineART subclass). **Plain upstream pi05 with `train_expert_only` is therefore still slow. Port this patch.**

---

## 5. YOLO target box

**Mechanism:** the box is **drawn into the image pixels**. No extra observation feature is added.
`policies/pi05/processor_pi05.py:48-160`, `YoloTargetBoxProcessorStep` (registry name `pi05_yolo_target_box_processor_step`), is inserted right after `to_batch_processor` (`:286-293`), before normalisation and tokenisation:
```python
results = self._model.predict(images, conf=self.conf, device=self.device, verbose=False)   # BCHW float [0,1], 640x480
for image, task, result in zip(images, tasks, results, strict=True):
    target_ids = [i for i, name in names.items() if name in task.lower()]   # class name must appear in the prompt
    match = torch.isin(boxes.cls.long(), torch.tensor(target_ids, ...))
    for xyxy in boxes.xyxy[match].tolist(): _draw_box(image, xyxy, self.thickness)   # green (0,1,0) outline, 12 px
```
- Every detection of the class named in the prompt gets a box, not just the top one, because demos grab any sock. If nothing matches, the frame is unchanged.
- The box is applied to one camera only (`yolo_camera_key`, default `observation.images.base`; after `--rename_map` it is `observation.images.base_0_rgb`). `conf=0.5`.
- Thickness 12 px at 640 wide becomes about 4 px after the resize to 224.
- The step logs `/policy/yolo_target` and `/policy/yolo_detections` to Foxglove when that server is active.
- Weights load from a local `.pt` or `"<user>/<repo>/<file>"` on the Hub (`_yolo_file`, `:60-66`). The live config points at `vicshi97/pi05_policy_sock-garbage-merged_3.0_yolo_20k/yolo/best.pt`.
- **Model:** a custom **`yolo11n`** (ultralytics, AGPL; extra `lerobot[yolo]`) trained on 2 classes, `sock` and `garbage`.

**Label pipeline** (`examples/yolo_target/`):
1. `autolabel.py` drafts labels with **Grounding DINO** (`IDEA-Research/grounding-dino-base`):
   - It keeps 1 of every 180 base-camera frames.
   - Queries: "a sock." and "a crumpled ball of paper.", one query per call.
   - It drops boxes larger than 40 % of the frame, applies NMS at IoU 0.5 and writes a YOLO-format dataset.
   - The labels are then reviewed by hand (X-AnyLabeling or Roboflow) and the detector trained with `yolo detect train data=... model=yolo11n.pt epochs=100 imgsz=640`.
2. `check_boxes.py` renders a 4×4 grid of boxed random frames to verify the result.
3. **Training time:** `bake_boxes.py` copies the dataset, decodes the base videos (NVDEC), runs the **same processor step** per frame with that episode's task, and re-encodes the video (`hevc_nvenc`, `bf=0`, same GOP and CRF).
   This produced `vicshi97/sock-garbage-merged_3.0_yolo`: base is HEVC, wrist remains AV1. Training then runs **without** `--policy.yolo_model`.
4. **Inference time:** `add_yolo_step.py` patches `policy_preprocessor.json` of the trained checkpoint to insert the step, using the renamed camera key. The step then runs live on the GPU (PC side).
   The published `_3.0_yolo_20k` and `_3.0_yolo_lora_10k` preprocessors already contain it.
5. Alternative: set `--policy.yolo_model=...` during training to run YOLO online inside the preprocessor.

---

## 6. DAgger / interventions / dataset merging
- **No fork-specific DAgger code.** It is upstream `lerobot-rollout --strategy.type=dagger` (`rollout/strategies/dagger.py`, config `rollout/configs.py:142-252`):
  - Keyboard: `space` pause/resume, `tab` correction, `enter` upload.
  - Pedal: an optional USB footswitch.
  - `record_autonomous=False` (default) makes each correction its own episode. `True` records everything and tags corrections `intervention=True`.
  - `smooth_handover` drives the actuated leader to the follower pose on pause.
- Merging: the dataset names (`sock-grab{2..5.1}` → `sock-garbage-merged_{1.0,2.0,3.0}`) show the datasets were merged, presumably with upstream `lerobot-edit-dataset` (merge op). No merge script exists in the repo.
  `merged_3.0` has 260 episodes, 111,830 frames, 30 fps, and 2 tasks (sock and garbage pick-and-place).
- The repo has no balancing, filtering or inspection tools apart from `check_boxes.py` and the Foxglove and `--show-images` previews.

## 7. Dataset recording / tooling on the Pi
`lerobot_gamepad_control_server.py`:
- Accepts `--repo-id --task --num-episodes --episode-time 60 --reset-time 30 --fps 30 --cameras` and builds or resumes a `LeRobotDataset` under `~/.cache/huggingface/lerobot/<repo>` (`:552-596`).
- Keyboard on the Pi: Enter saves the episode, `r` re-records it, `q` quits.
- Caveat: frames are appended **per received client action**, not on a fixed fps clock (`:862-869`). Timing is only as regular as the client's 30 Hz loop, which is one reason to prefer `lerobot-record`.

## 8. Cameras
- 2 UVC USB cams, **640×480 MJPG, V4L2**: `base` (on the tracked chassis, with an automatic **ROTATE_180** unless overridden: `inference_server.py:363-368`, `gamepad_control_server.py`, `inference_direct.py:120-121`) and a wrist cam.
  The wrist cam was called `front` in early datasets and ACT, and `wrist` in the `merged_*` datasets.
- 30 fps for recording; the dataset is 30 fps AV1. The inference server docstring example uses **15 fps** at runtime, to save Pi CPU and bandwidth.
- `CameraBuffer` returns the last good frame, or a **black frame**, when a camera stalls, and reconnects in the background (`inference_server.py:393-460`). There were several "camera freeze" fix commits.
- pi0.5 keys: `base_0_rgb`, `wrist_0_rgb` via `rename_map`. `empty_cameras=0`.

## 9. Pi-specific choices vs one DGX Spark (aarch64, CUDA, LeRobot 0.7)
| Pi/PC split choice | On a single DGX Spark |
|---|---|
| JSON/TCP protocol, base64 **JPEG q70** frames, blocking obs round-trip per inference (`remote_tcp_follower`, `lerobot_inference_*`) | Drop it. Use `so101_follower` with local OpenCV cameras directly in `lerobot-rollout`. This removes JPEG artefacts (a train/test gap against AV1 training video), network jitter and the extra blocking round-trip. |
| 15 fps cameras at inference to spare the Pi | Run 30 fps, matching the dataset fps. |
| ACT with temporal ensembling on the Pi CPU (`lerobot_inference_direct.py`) | Not needed. Use GPU ACT with `temporal_ensemble_coeff=0.01, n_action_steps=1`, or pi0.5 with `--inference.type=rtc`. |
| `--action_smoothing_alpha` EMA to hide jitter from latency or packet bursts | Try RTC plus `--interpolation_multiplier` first. If you still want the EMA, port the 10-line patch, since **upstream 0.7.1 lacks `action_smoothing_alpha`**. Keep alpha around 0.5–0.7, because lag ≈ (1-a)/a ticks. |
| Windows-only items (`pretrained_path: str` patch, cu128 wheels on win32, COM ports) | Irrelevant. aarch64 needs CUDA torch wheels for sbsa/arm64. |
| GPIO/L298N/ESP32 track motors, Isaac Sim twin | Irrelevant for a fixed arm. |
| YOLO via ultralytics on the PC GPU | Works on aarch64 CUDA. Running it live adds ~ms per frame; the baking approach still saves training time. `bake_boxes.py` uses `hevc_nvenc` and NVDEC, so check NVENC availability on Spark (GB10) or fall back to `libsvtav1`. |
| pi0.5 `train_expert_only` speed patch | **Still worth porting to 0.7**: upstream pi05 does not set `suppress_prefix_grads`. Spark's 128 GB unified memory also allows **full** fine-tuning or LoRA without checkpointing. `gradient_checkpointing=false` is faster if it fits. |
| `drop_last=True` local patch | Optional. Pass a batch size that divides the dataset, or keep the patch. |
| PID untouched (P=16, D=32, Acc=254) | Same arm, same defaults. If motion is still harsh, the fork offers no guidance; consider `max_relative_target` or a lower `Acceleration` as our own experiments. |

## 10. Key takeaways for us
1. Smoothness in this project comes from upstream RTC, upstream interpolation and his EMA patch. The servos keep their defaults.
2. pi0.5 recipes:
   - Expert-only: bf16, checkpointing, 20k steps at batch 16, lr 2.5e-5 cosine.
   - LoRA: r=32 and α=32 on LM+expert attention and MLP, with full training of the action and time projections, 10k steps, lr 2.5e-4.
   Both start from `lerobot/pi05_base`, use 2 cams at 480×640 resized to 224, chunk 50 and 10 flow steps.
3. ACT recipe: 100k steps at batch 8, lr 1e-5, chunk 100.
4. YOLO target: a box burned into the base image. The class name must occur in the prompt. Bake offline for training and patch the step into the preprocessor for inference.
5. DAgger and merging use upstream tools. The repo has no custom data tools beyond the YOLO scripts.
