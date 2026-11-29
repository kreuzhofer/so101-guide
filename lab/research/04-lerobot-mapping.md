# 04 — Mapping the @walnut_sensei improvements onto LeRobot 0.7.0 (DGX Spark)

Research date: 2026-11-29. Primary source: the `v0.7.0` tag of `huggingface/lerobot`
(commit `410c095eacc0011d998a73383eb94abed2715af0`, tagged 2026-11-05), cloned and grepped
directly. Source links below use
`https://github.com/huggingface/lerobot/blob/v0.7.0/<path>`; docs are cited by their file in
`docs/source/` at that tag (rendered at `https://huggingface.co/docs/lerobot/<page>`; the rendered
"main" docs may drift from 0.7.0, the tag is authoritative).

Legend: **[src]** verified in v0.7.0 source/docs, **[web]** third-party source, **[est]** my
estimate, **[unverified]** could not confirm.

---

## 0. Things that changed in 0.7.0 and matter for the guide (read first)

From the v0.7.0 release notes (https://github.com/huggingface/lerobot/releases/tag/v0.7.0) and
confirmed in source:

| Change | Consequence for the guide | Evidence |
|---|---|---|
| `lerobot.async_inference` / `lerobot[async]` **removed** | Old `python -m lerobot.async_inference.policy_server` / `robot_client` commands no longer exist. Replaced by `lerobot-policy-server` + `lerobot-rollout --inference.type=remote` (extra `lerobot[remote]`, Zenoh transport). | release notes; `docs/source/remote_inference.mdx` ("Migrating from lerobot[async]"); `pyproject.toml` `[project.scripts]` |
| `lerobot-record` is data collection **only** | Policy evaluation/deployment moved to **`lerobot-rollout`** (strategies `base`, `sentry`, `highlight`, `dagger`, `episodic`). `lerobot-record` rejects `eval_` dataset names and has no policy flag. | `src/lerobot/scripts/lerobot_record.py` L17, L201, L469-474; `docs/source/inference.mdx` |
| Feetech now via **rustypot** (`SerialMotorsBus`) | `lerobot[feetech]` installs `rustypot`, not `feetech-servo-sdk`. Calibration files unchanged. | release notes; `pyproject.toml` (`serial-motors = rustypot-dep + pyserial-dep`) |
| Linux torch from PyPI = CUDA 13 builds (driver >= 580.65) | Good for DGX Spark (CUDA 13 driver). `cu128` index gone. | `docs/source/installation.mdx` L72, L216-233 |
| `--wandb.*` -> `--trackio.*` | Training logging flags renamed. | release notes; `docs/source/act.mdx` uses `--trackio.enable=true` |
| `--policy.use_peft=true` alone now really trains LoRA | Earlier versions silently full-fine-tuned. | release notes; `src/lerobot/configs/train.py` L307-320 |
| `dtype` is the single precision key | `--policy.dtype=bfloat16`. | release notes |
| `transformers` pinned `>=5.22,<5.23` from PyPI | **No special transformers branch** is needed for pi0/pi05 any more (that was the 0.4.x situation). | `pyproject.toml` `transformers-dep` |
| `requires-python >=3.12` | Combined with rustypot wheels (cp310-cp313 aarch64 only) -> **use Python 3.12 or 3.13** on the Spark. | `pyproject.toml` L32; https://pypi.org/project/rustypot/#files |

---

## 1. Policies in 0.7.0: `--policy.type` names, checkpoints, extras, memory

Registered `PreTrainedConfig` types (grep of `register_subclass` in `src/lerobot/policies/`) **[src]**:

`act`, `diffusion`, `vqbet`, `tdmpc`, `multi_task_dit`, `smolvla`, `pi0`, `pi05`, `pi0_fast`,
`groot`, `xvla`, `wall_x`, `wall_oss_05`, `eo1`, `evo1`, `molmoact2`, `dm05`, `fineart_vla`,
`flux3`, `fastwam`, `longwam`, `lawam`, `lingbot_va`, `lingbot_vla_v2`, `vla_jepa`, `g05`,
`cosmos3_nano`, `cosmos3_edge`, `gaussian_actor` (RL actor, HIL-SERL).

Note the exact spellings: **`pi0_fast`** (not `pi0fast`), **`wall_x`**, **`pi05`**.

### Policies relevant to an SO-101 guide

| `--policy.type` | Base checkpoint (from docs) | Extra | Default chunk / n_action_steps | Trainable-part flags | Doc-recommended recipe |
|---|---|---|---|---|---|
| `act` | none (train from scratch; ResNet-18 ImageNet backbone) | none (base install) | 100 / 100 | — | defaults; ~100k steps "few hours on a single GPU"; HIL example uses 50k steps, bs 32 (`docs/source/act.mdx`, `hil_data_collection.mdx`) |
| `diffusion` | none | `lerobot[diffusion]` | — | — | — |
| `smolvla` | `lerobot/smolvla_base` (450M) | `lerobot[smolvla]` | 50 / 50 | defaults **`freeze_vision_encoder=True`, `train_expert_only=True`**, `train_state_proj=True` | `--policy.path=lerobot/smolvla_base --batch_size=64 --steps=20000` + `--rename_map` to `camera1..3`; "~4 h on one A100" (`docs/source/smolvla.mdx` L49-71) |
| `pi0` | `lerobot/pi0_base`, `lerobot/pi0_libero` | `lerobot[pi]` | 50 / 50 | `freeze_vision_encoder`, `train_expert_only` (both default false) | `--policy.type=pi0 --policy.pretrained_path=lerobot/pi0_base --policy.dtype=bfloat16 --policy.gradient_checkpointing=true --policy.compile_model=true --steps=3000 --batch_size=32` (`docs/source/pi0.mdx` L58-73) |
| `pi05` | `lerobot/pi05_base`, `lerobot/pi05_libero_base` | `lerobot[pi]` | 50 / 50 | `freeze_vision_encoder`, `train_expert_only` (default false), `rtc_training_max_delay` (default 0) | LIBERO: bs 64, 30k steps, "sized for a single 80 GB GPU"; frozen-VLM variant with `freeze_vision_encoder=true train_expert_only=true` (`docs/source/pi05.mdx`) |
| `pi0_fast` | `lerobot/pi0fast-base` | `lerobot[pi]` | 50 / 50 (docs use `n_action_steps=10`) | — | needs FAST tokenizer (`lerobot-train-tokenizer`); docs example bs 4, 100k steps (`docs/source/pi0fast.mdx`) |
| `groot` | `--policy.base_model_path=nvidia/GR00T-N1.7-3B` | `lerobot[groot]` | 40/40 (docs use 16) | `tune_llm=False`, `tune_visual=False`, `tune_projector=True`, `tune_diffusion_model=True`, `lora_rank` | bs 64, 20k steps, `--policy.use_bf16=true`, relative actions (`docs/source/groot.mdx` L75-100) |
| `xvla` | `lerobot/xvla-base` (`--policy.path`) | `lerobot[xvla]` | 32 / 32 | `freeze_vision_encoder`, `freeze_language_encoder`, `train_policy_transformer`, `train_soft_prompts` | `--policy.dtype=bfloat16 --policy.action_mode=auto --steps=20000` (`docs/source/xvla.mdx` L120-150) |
| `wall_x` | (see `docs/source/walloss.mdx`) | `lerobot[wallx]` | 32 / 32 | — | not researched in depth |

Config defaults cited from `src/lerobot/policies/{pi0,pi05,pi0_fast,smolvla,groot,xvla,wall_x}/configuration_*.py`.
pi0/pi05/pi0_fast all default `dtype=float32`, `gradient_checkpointing=False`, `compile_model=False`
(`compile_mode="max-autotune"`), `optimizer_lr=2.5e-5`, `scheduler_warmup_steps=1000`,
`scheduler_decay_steps=30000`, `num_inference_steps=10` — so **always pass
`--policy.dtype=bfloat16 --policy.gradient_checkpointing=true`** on the Spark.

Gotchas from the pi05 doc **[src]** (`docs/source/pi05.mdx`):
- The PaliGemma tokenizer (`google/paligemma-3b-pt-224`) is **gated**: accept the licence and `hf auth login` first.
- pi05 normalises STATE/ACTION with **quantiles** (needs `q01`/`q99` in `meta/stats.json`). Fix with
  `lerobot-edit-dataset --repo_id X --new_repo_id X --operation.type recompute_stats --operation.overwrite true`
  (output lands in `$HF_LEROBOT_HOME/X`; train with `--dataset.root=...`), or pass
  `--policy.normalization_mapping='{"ACTION":"MEAN_STD","STATE":"MEAN_STD","VISUAL":"IDENTITY"}'`.
- `--policy.path` loads weights **and** config; `--policy.pretrained_path` loads weights only and
  resets e.g. `n_action_steps` to defaults (needs `--policy.type`).
- Optional relative actions (`--policy.use_relative_actions=true --policy.relative_exclude_joints='["gripper"]'`,
  needs `recompute_stats --operation.relative_action true --operation.chunk_size 50`).
- Optional MEM short-horizon visual memory (`--policy.use_visual_memory=true ...`) — not compatible with remote inference.

### Memory and time

LeRobot's own sizing table (`docs/source/hardware_guide.mdx` L11-17, "indicative", peak VRAM at
batch 8, AdamW) **[src]**: ACT ~2-6 GB; diffusion ~8-14 GB; SmolVLA ~10-16 GB; pi0/pi0_fast/pi05/xvla/wall_x
~24-40 GB; groot/eo1 ~24-40 GB. All fit easily into the Spark's 128 GB unified memory (minus OS and
dataloader workers); **the Spark is compute/bandwidth-bound, not memory-bound**.

Reference throughput, 4xH100 80 GB, batch 32 per GPU, 5000 steps (`hardware_guide.mdx` L57-63) **[src]**:
SmolVLA full (`freeze_vision_encoder=false train_expert_only=false`) 27 min, `update_s` 0.312;
pi05 full (`gradient_checkpointing=true dtype=bfloat16`, vision + expert trained) 3 h 41 min, `update_s` 2.548.

DGX Spark data point **[web]**: Arm Learning Path, SmolVLA fine-tune on SO-101 on a DGX Spark
(LeRobot v0.6.0, torch 2.11.0+cu128): `--policy.path=lerobot/smolvla_base --batch_size=64 --steps=20000`
"fits in memory" and took **~30 h** (~0.19 step/s, ~12 samples/s).
https://learn.arm.com/learning-paths/laptops-and-desktops/finetune-smolvla-lerobot/6-finetune-smolvla/ ,
install page https://learn.arm.com/learning-paths/laptops-and-desktops/finetune-smolvla-lerobot/2-install-lerobot/

**[est]** Scaling those two anchors: one H100 does ~100 samples/s SmolVLA-full and ~12.5 samples/s
pi05-full; the Spark did ~12 samples/s SmolVLA (default = frozen VLM, so it is if anything an
optimistic comparison), i.e. **roughly 8-10x slower than one H100**. pi05 full fine-tune at bs 32 x
30k steps (~1M samples) would then be ~1.5 samples/s -> **~7 days**, which matches the "7 days"
figure walnut_sensei quoted. Expert-only/LoRA removes the backward pass through the 3B VLM (forward
still runs), and with fewer steps (small dataset, 5-10 epochs) ~10 h is plausible. Not measured.

Step budget rule of thumb from LeRobot **[src]** (`hardware_guide.mdx` L24-30, L72): imitation
learning "typically converges in 5-10 epochs"; `steps_per_epoch = ceil(frames / batch)`; when you
shorten training also set `--policy.scheduler_decay_steps≈--steps` and `--save_freq`. Example: 50
episodes x 20 s x 30 fps = 30k frames; bs 32 -> ~940 steps/epoch -> 5-10k steps.

---

## 2. PEFT / LoRA and freezing in `lerobot-train`

Install: `lerobot[peft]` (= transformers + `peft>=0.18,<1.0`) **[src]** (`pyproject.toml`).

Flags (`PeftConfig` in `src/lerobot/configs/default.py` L210-240; `TrainPipelineConfig.peft` in
`src/lerobot/configs/train.py` L188, L307-320) **[src]**:

| Flag | Default | Meaning |
|---|---|---|
| `--peft.method_type` | `LORA` | PEFT method |
| `--peft.r` | 16 | rank |
| `--peft.lora_alpha` | None (PEFT default 8) | docs: use `alpha == r` or `2r` |
| `--peft.target_modules` | policy default | suffix list, regex or `all-linear` |
| `--peft.full_training_modules` | policy default | fully trained + saved modules (`modules_to_save`) |
| `--peft.init_type` | None | adapter init |
| `--policy.use_peft=true` | false | same as `--peft.method_type=LORA` with defaults |

**Default LoRA targets = the action expert only** **[src]**:
- pi05 (`src/lerobot/policies/pi05/modeling_pi05.py` L1614-1628):
  `(.*\.gemma_expert\..*\.self_attn\.(q|v)_proj|model\.(action_in_proj|action_out_proj|time_mlp_in|time_mlp_out))`
- smolvla (`modeling_smolvla.py` L473-482): `lm_expert` q/v proj + state/action/time projections.
- pi0 has its own default (`modeling_pi0.py` L1168).

So walnut_sensei's "pi0.5 LoRA, only the action expert" is literally the LeRobot 0.7 default:

```bash
lerobot-train \
  --dataset.repo_id=${HF_USER}/so101_task \
  --policy.type=pi05 --policy.pretrained_path=lerobot/pi05_base \
  --peft.method_type=LORA --peft.r=16 --peft.lora_alpha=32 \
  --policy.optimizer_lr=2.5e-4 \
  --policy.dtype=bfloat16 --policy.gradient_checkpointing=true \
  --policy.scheduler_decay_steps=10000 --steps=10000 --batch_size=32 \
  --policy.device=cuda --output_dir=outputs/pi05_lora --job_name=pi05_lora
```
(LR x10 vs full fine-tune is the PEFT doc's advice: `docs/source/peft_training.mdx`.) The exact
combination above has **not** been run by me; it is assembled from documented flags.

Non-PEFT alternative **[src]**: `--policy.train_expert_only=true` (freezes the whole VLM, trains
expert + projections) and/or `--policy.freeze_vision_encoder=true` (pi0/pi05; smolvla has both true by
default). Implemented in `modeling_pi05.py` L380-470.

Other knobs **[src]**: `--policy.gradient_checkpointing=true`, `--policy.dtype=bfloat16`,
`--policy.compile_model=true` (+ `--policy.compile_mode`), `--policy.optimizer_fused=true`,
`--accelerator.mixed_precision={no,fp16,bf16}` (`src/lerobot/configs/accelerator.py` L336-351),
`--ema.enable=true`, gradient accumulation (`--accelerator.gradient_accumulation.*`), FSDP2/HSDP for
multi-GPU (`docs/source/multi_gpu_training.mdx`; PEFT works under FSDP2). GR00T uses its own
`--policy.lora_rank`, and MolmoAct2 `--policy.train_mode_vlm={fft,lora,freeze}`.

Loading at deployment: `lerobot-rollout` detects PEFT adapters and wraps with
`PeftModel.from_pretrained` (`src/lerobot/rollout/context.py` L83, L303) **[src]**.

---

## 3. RTC, ACT temporal ensembling, async/remote inference

### 3a. Real-time chunking (RTC)

Policies whose `supports_rtc()` returns True **[src]** (grep of `modeling_*.py`): **`pi0`, `pi05`,
`smolvla`**, `groot`, `evo1`, `molmoact2` (continuous actions), `lingbot_vla_v2`, plus `fineart_vla`
(inherits pi05). **ACT, diffusion, xvla, pi0_fast: no RTC** (`src/lerobot/remote_inference/README.md`
"Policy support"). RTC is for flow-matching chunk policies.

Enable at inference (no retraining needed, `guided` mode) **[src]** (`docs/source/rtc.mdx`,
`docs/source/inference.mdx` L298-382):

```bash
lerobot-rollout --strategy.type=base \
  --policy.path=${HF_USER}/pi05_so101 \
  --inference.type=rtc \
  --inference.rtc.execution_horizon=10 \
  --inference.rtc.max_guidance_weight=10.0 \
  --inference.rtc.prefix_attention_schedule=LINEAR \
  --robot.type=so101_follower --robot.port=/dev/ttyACM0 \
  --robot.cameras="{ front: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
  --task="pick up the cube" --device=cuda
```

Defaults (`src/lerobot/policies/rtc/configuration_rtc.py` L66-80, `src/lerobot/inference/factory.py`
L85-91): `mode=guided`, `execution_horizon=10`, `max_guidance_weight=10.0`, schedule `LINEAR`
(docs suggest `EXP` to start), `queue_threshold=30`, `action_starvation_grace_s=1.0`,
`max_observation_age_s=5`, `action_timeout_s=10`, `startup_timeout_s=120`. Doc guidance: horizon
8-12; weight 10 for 10-step flow matching. HIL doc example uses `execution_horizon=20,
max_guidance_weight=5.0, LINEAR`.

**Training-time RTC (new in 0.7, pi05 only)**: train with `--policy.rtc_training_max_delay=10`
(must be < `chunk_size`), deploy with `--inference.rtc.mode=trained`; constraint
`max_delay <= execution_horizon <= chunk_size - max_delay` and `--inference.queue_threshold >= max_delay`.
Avoids the guidance backward pass at inference — cheaper on the Spark (`docs/source/pi05.mdx`
"Optional training-time RTC"; paper https://arxiv.org/abs/2512.05964).

SO-101 followers declare position-hold support, which RTC/remote need for graceful waiting
(`inference.mdx` L336-346) **[src]**. Offline RTC visualisation: `examples/rtc/eval_dataset.py`.

Smoothing complement for any policy: `--interpolation_multiplier=N` sends N interpolated servo
commands per policy action (control at fps x N), recording stays at `--fps`
(`inference.mdx` L552; `hil_data_collection.mdx` L123) **[src]**.

RTC paper: https://arxiv.org/abs/2506.07339 ; PI blog https://www.physicalintelligence.company/research/real_time_chunking

### 3b. ACT temporal ensembling

`temporal_ensemble_coeff: float | None = None` in `src/lerobot/policies/act/configuration_act.py`
L100 (comment: original ACT value 0.01); `__post_init__` raises if `n_action_steps > 1` with
ensembling (L120-124) **[src]**. `lerobot-rollout` applies CLI overrides on top of a checkpoint's
config (`src/lerobot/rollout/configs.py` L424-440), so it can be switched on at deployment
without retraining:

```bash
lerobot-rollout --strategy.type=base --inference.type=sync \
  --policy.path=${HF_USER}/act_so101 \
  --policy.temporal_ensemble_coeff=0.01 --policy.n_action_steps=1 \
  --robot.type=so101_follower --robot.port=/dev/ttyACM0 ...
```
Must use the `sync` backend (policy runs every tick). The remote backend requires temporal
ensembling **disabled** (`remote_inference.mdx` "Supported policies"). ACT inference costs a few ms
on a GPU, so per-tick inference at 30 Hz is fine on the Spark **[est]**.

### 3c. Async / remote inference — needed on one machine?

**No, not for the DGX-Spark-only setup.** The docs state the use cases are a robot computer
without (enough) GPU, or wanting continuous motion when inference takes a noticeable fraction of a
chunk (`docs/source/remote_inference.mdx` intro). For the latter, on a single machine, use **local
RTC** (`--inference.type=rtc`): "inference runs in a background thread of the rollout process, on the
same machine, without a server. Remote inference on the same host still uses two processes and
`--inference.type=remote`, and offers alignment and blending for policies without RTC"
(`remote_inference.mdx` L48; `rtc.mdx` "How RTC relates to remote inference") **[src]**.

When remote still makes sense on one box: a non-RTC chunk policy (ACT without ensembling, XVLA)
where you want overlapped inference with `--inference.chunk_merge=aligned` + blending, or to keep a
heavy model process alive across robot restarts. Commands: `lerobot-policy-server --config_path=server.yaml`
(copy `examples/remote_inference/server.yaml`) and `lerobot-rollout --inference.type=remote
--inference.endpoint=tcp/127.0.0.1:7447 --inference.deployment=... --inference.semantics=so101-degrees-gripper-percent-v1 ...`
(extra `lerobot[remote]`: eclipse-zenoh, msgpack). Hardware-validated through remote: ACT,
SmolVLA, XVLA, EVO1, LaWAM; pi0/pi05 only "candidates" (`src/lerobot/remote_inference/README.md`
L142-168).

---

## 4. Human-in-the-loop / DAgger, HIL-SERL, dataset tools

### DAgger (the interventions feature walnut_sensei used)

`lerobot-rollout --strategy.type=dagger` **[src]** (`docs/source/hil_data_collection.mdx`,
`docs/source/inference.mdx` L116-171). SO-101 leader is explicitly supported: the leader has
torque control and `send_feedback()` writes `Goal_Position`
(`src/lerobot/teleoperators/so_leader/so_leader.py`), so on pause the leader arm **moves to mirror
the follower** for a jump-free handover.

```bash
lerobot-rollout --strategy.type=dagger \
  --policy.path=outputs/act/checkpoints/last/pretrained_model \
  --robot.type=so101_follower --robot.port=/dev/ttyACM0 \
  --teleop.type=so101_leader --teleop.port=/dev/ttyACM1 \
  --robot.cameras="{...same as dataset...}" \
  --dataset.repo_id=${HF_USER}/so101_hil --dataset.single_task="Grasp the block" \
  --strategy.num_episodes=30 [--strategy.record_autonomous=true] \
  [--inference.type=rtc ...]   # for pi0/pi05/smolvla
```

Keys: `Space` pause/resume policy, `Tab` start/stop correction (only while paused), `Enter` push
(corrections-only mode), `ESC` stop. `--strategy.input_device=pedal` for a USB foot pedal.
Default records only correction windows (one episode each); `record_autonomous=true` records both
with time-based episode rotation. Frames carry an `intervention` bool column. Other flags:
`--strategy.smooth_handover` (default true), `--strategy.upload_every_n_episodes` (5).
The dataset name gets a `_YYYYMMDD_HHMMSS` suffix.

Merge workflow (from the doc): `remove_feature` the `intervention` column, then `merge` with the demo
dataset, then fine-tune from the previous checkpoint with `--policy.path=...`.

Other rollout strategies useful for the guide: `episodic` (= old `lerobot-record --policy`
evaluation with leader for resets, `→` end episode / `←` re-record), `highlight` (ring-buffer, press
`s` to keep the last N seconds — good for capturing failures), `sentry` (continuous recording),
`--interactive=true` with `/start`, `/subtask <text>` (language re-instruction), `/reset`, `/stop`.

### HIL-SERL (RL, different thing)

`docs/source/hilserl.mdx`: SAC actor/learner with reward classifier and gamepad/leader
interventions; needs `lerobot[hilserl]` (placo kinematics, gym-hil, grpcio) and the SO-101 URDF
from TheRobotStudio/SO-ARM100. It is a separate RL pipeline, not what walnut_sensei described.
**[unverified]** whether `placo`/`pin` (cmeel) wheels install cleanly on aarch64.

### Dataset tools **[src]**

`lerobot-edit-dataset --operation.type ...` (`src/lerobot/scripts/lerobot_edit_dataset.py` L280-349,
`docs/source/using_dataset_tools.mdx`): `delete_episodes`, `split` (fractions or indices), `merge`
(`--operation.repo_ids "[...]"`, same features/fps/robot required), `remove_feature`,
`modify_tasks` (set one task, per-episode tasks, or replace strings — useful for language
conditioning), `convert_image_to_video`, `recompute_stats` (quantiles, relative actions),
`reencode_videos`, `info`. Visualisation: `lerobot-dataset-viz` (rerun, extra `dataset_viz`) and the
browser Space https://huggingface.co/spaces/lerobot/visualize_dataset . Also `--dataset.episodes` /
`--dataset.exclude_episodes` in training (`src/lerobot/configs/default.py`).

### Balanced multi-task data, language conditioning, YOLO box

- **Balancing**: there is **no per-task/per-dataset sampling weight** in `DatasetConfig` at 0.7
  (fields checked in `src/lerobot/configs/default.py` L30-62). `--sample_weighting` exists but is
  RA-BC progress weighting (`src/lerobot/utils/sample_weighting.py`). Balance by recording equal
  episode counts per task, `delete_episodes`/`exclude_episodes` to trim, then `merge`.
  The `repo_id` comment mentions a list of datasets but the field is typed `str` — **[unverified]**
  whether list concatenation still works; `merge` is the documented route.
- **Language conditioning**: SmolVLA/pi0/pi05/xvla consume the per-episode `task` string
  (`--dataset.single_task` when recording; `--task` at rollout). Multi-task = record each task
  under its own `single_task` and merge, or fix with `modify_tasks`. 0.7 also adds recipe-driven
  language columns (`docs/source/language_and_recipes.mdx`) for subtask/VQA-style supervision, and
  `/subtask` in interactive rollout. ACT ignores language.
- **YOLO target box drawn into the image**: **nothing built in** (no `yolo` anywhere in source).
  Implement as a custom robot-observation processor step that draws the box on the camera frame,
  and apply it identically at record time and at rollout (`build_rollout_context(...,
  robot_observation_processor=...)`, `docs/source/inference.mdx` L600-634;
  `docs/source/implement_your_own_processor.mdx`). The rollout viewer can already *display*
  policy-predicted boxes (`inference.mdx` L276-286), but that is visualisation only.

---

## 5. STS3215 servo smoothness

What LeRobot 0.7 writes at connect **[src]**:
- `SOFollower.configure()` (`src/lerobot/robots/so_follower/so_follower.py` L145-157): torque off,
  `bus.configure_motors()`, position mode, then `P_Coefficient`/`I_Coefficient`/`D_Coefficient`
  from config; gripper additionally `Max_Torque_Limit=500` (50 %), `Protection_Current=250`,
  `Overload_Torque=25`.
- Config (`src/lerobot/robots/so_follower/config_so_follower.py` L23-56):
  `position_p_coefficient=16`, `position_i_coefficient=0`, `position_d_coefficient=32` (**now CLI
  flags**: `--robot.position_p_coefficient=...`), `max_relative_target=None` (scalar or per-motor
  dict, clamps each step's target delta — safety/smoothing), `use_degrees=True`,
  `num_read_retries=2`, `disable_torque_on_disconnect=True`.
- `MotorsBus.configure_motors()` (`src/lerobot/motors/motors_bus.py` L572-597):
  `Return_Delay_Time=0` (factory 250 = 500 µs), `Maximum_Acceleration=254`, `Acceleration=254`
  (i.e. effectively no acceleration ramp), clears STS3215 Phase bit 4. Acceleration is a function
  argument, **not** a CLI flag — lowering it needs a small patch/wrapper.
- Leader (`so_leader.py` `configure()`): torque disabled, same `configure_motors()`, position mode.

What people tune **[web]**:
- Lower `P_Coefficient` to reduce jitter/oscillation; LeRobot itself uses 16 instead of the
  firmware default 32 for that reason. Issue #1333 reports wrist_roll jitter on an STS3215 SO-100
  and lowering P 16 -> 4 reduced it: https://github.com/huggingface/lerobot/issues/1333 .
- `max_relative_target` (e.g. 5-10 per step) to cap jumps when a new chunk starts.
- Lowering `Acceleration` (e.g. to tens instead of 254) for a trapezoidal ramp — smoother but more
  lag. **[unverified]** no LeRobot-documented recommended value; STS register units not confirmed.
- Smoothing in the software path is now first-class: `--interpolation_multiplier`, RTC, ACT
  temporal ensembling, and in remote mode `chunk_merge=aligned` + blending.
- Jitter often originates in demonstrations (shaky leader motion); smooth data helps:
  https://discourse.openrobotics.org/t/optimization-of-piper-robotic-arm-motion-control-via-lerobot-transplantation/52268

---

## 6. DGX Spark / aarch64 issues

| Item | Status for LeRobot 0.7 on Spark | Evidence |
|---|---|---|
| **PyTorch CUDA wheels on aarch64** | Since torch 2.11, PyPI ships CUDA 13.0 aarch64 wheels (before: CPU-only on aarch64 PyPI — the classic trap). LeRobot 0.7 takes torch from PyPI (`torch>=2.7,<2.16`) -> plain `uv sync`/`pip install` should get CUDA torch. Verify `torch.version.cuda` and `torch.cuda.get_device_capability()==(12,1)`. | https://pytorch.org/blog/vllm-and-pytorch-work-together-to-improve-the-developer-experience-on-aarch64/ ; https://dev-discuss.pytorch.org/t/transitioning-pypi-cuda-wheels-to-cuda-13-0-as-the-stable-release-2-11/3325 ; `docs/source/installation.mdx` L216-233 |
| **sm_121 (GB10) support** | Mixed reports: older torch warned "capability 12.1 > max 12.0" (cosmetic per NVIDIA staff); CUDA>=12.8 ARM builds said to support Spark; complaints about missing sm_121-tuned cuBLAS/cuDNN kernels. | https://forums.developer.nvidia.com/t/dgx-dashboard-playbook-pytorch-in-sample-code-not-supporting-cuda-12-1/350762 ; https://discuss.pytorch.org/t/dgx-spark-gb10-cuda-13-0-python-3-12-sm-121/223744 ; https://forums.developer.nvidia.com/t/request-for-sm-121-tuned-kernels-in-cudnn-cublas-dgx-spark-training-throughput-gap/371094 |
| **torchcodec** | LeRobot pins `torchcodec>=0.11.0,<0.18` on linux aarch64 ("wheels since 0.11.0, needs torch>=2.11"); PyPI torchcodec 0.17 has aarch64 wheels, CUDA-enabled by default on Linux aarch64. Needs ffmpeg (system ffmpeg OK with torch>=2.10). Falls back to PyAV if unavailable — which is much slower for training (NVIDIA's GR00T playbook on Blackwell reports 5-6 s/step on pyav vs <1 s with torchcodec, GPU util 3-30 %). | `pyproject.toml` `dataset` extra comments; https://pypi.org/project/torchcodec/ ; `docs/source/installation.mdx` L76-117; https://build.nvidia.com/playbooks/gr00t/instructions.md (GB300, Isaac-GR00T repo, not LeRobot) |
| **flash-attn** | Not needed for act/smolvla/pi0/pi05 (pi05 sets eager attention, `modeling_pi05.py` L972, L1045). GR00T makes it optional (`use_flash_attention=False`, falls back to SDPA). No aarch64 upstream wheels; source build ~2 h; a DGX Spark setup guide reports libcudart.so.12 errors and recommends skipping it. | `src/lerobot/policies/groot/configuration_groot.py` L325-329, `groot_n1_7.py` L286-292; https://github.com/natolambert/dgx-spark-setup ; NVIDIA GR00T playbook |
| **transformers branch for pi0** | Obsolete: 0.7 uses PyPI `transformers>=5.22,<5.23`. | `pyproject.toml` |
| **rustypot (Feetech)** | aarch64 wheels for cp310-cp313 only -> Python 3.12/3.13. | https://pypi.org/project/rustypot/#files |
| **decord (GR00T)** | Only installed on x86_64 (`groot` extra marker), but `GrootConfig.video_backend="decord"` default. **[unverified]** whether the LeRobot GR00T training path actually hits decord; may need `--policy.video_backend` override. | `pyproject.toml` `groot`; `configuration_groot.py` L370 |
| **torch.compile** | **[unverified]** on GB10. On GB300 (sm_103) NVIDIA needed `TORCHDYNAMO_DISABLE=1` for a ptxas error — relevant for the **B300 cluster**. Treat `--policy.compile_model` / `--use_torch_compile` as optional, test first. RTC + compile needs >=3 warmup inferences. | NVIDIA GR00T playbook; `inference.mdx` L369-382 |
| **pageable H2D copies** | Forum report of ~50x slowdown for many small host-to-device copies from pageable memory on Spark (affects model loading patterns). | https://forums.developer.nvidia.com/t/dgx-spark-arm64-cuda-13-pathological-slowdown-for-many-small-h2d-copies-from-pageable-cpu-memory-50x-vs-pinned-impacts-pytorch-model-load-patt/354506 |
| **HIL-SERL deps (placo/pin)** | **[unverified]** on aarch64. | `pyproject.toml` `placo-dep` |
| **Community pi05 on Spark** | A HF model card (nevertmr/pi05_so101_...) reportedly documents pi05 on Spark with LeRobot 0.4.4, noting CPU-only PyPI torch then; page returned 401 to me — **[unverified]**. | search snippet only |

Older Arm Learning Path (v0.6.0) used `uv pip install -e ".[core_scripts,training,feetech,smolvla]"`
with torch 2.11.0+cu128 on the Spark and reported no aarch64 workarounds.

---

## 7. Mapping table: walnut_sensei technique -> LeRobot 0.7 on DGX Spark

| Technique | LeRobot 0.7 mechanism | Fits on Spark? |
|---|---|---|
| ACT + temporal ensembling | `--policy.temporal_ensemble_coeff=0.01 --policy.n_action_steps=1` (train or override at `lerobot-rollout`, sync backend) | Yes, trivially (ACT ~2-6 GB, train ~hours) |
| pi0.5 LoRA, expert only | `--policy.type=pi05 --policy.pretrained_path=lerobot/pi05_base --peft.method_type=LORA` (default targets = gemma_expert q/v + action/time projections) or `--policy.train_expert_only=true`; bf16 + grad checkpointing | Yes memory-wise; compute ~8-10x slower than H100 [est]; full FT ~days, LoRA/expert-only ~overnight [est] |
| RTC (no pauses) | `lerobot-rollout --inference.type=rtc` (pi0/pi05/smolvla guided); pi05 trained-RTC `--policy.rtc_training_max_delay` + `--inference.rtc.mode=trained` | Yes; inference latency on GB10 [unverified] — measure with the cadence report |
| Async inference | `lerobot-policy-server` + `--inference.type=remote` (replaces removed `lerobot.async_inference`) | Not needed on a single machine; use local RTC |
| DAgger / interventions | `lerobot-rollout --strategy.type=dagger --teleop.type=so101_leader` | Yes |
| YOLO box in image | Not built in; custom observation processor at record + rollout | Yes (YOLO small models are light) [est] |
| Balanced multi-task data | Equal episodes per task + `lerobot-edit-dataset` merge/delete; no sampler weights | n/a |
| Language conditioning | `task` string per episode (`--dataset.single_task`, `modify_tasks`), `--task`/`/subtask` at rollout; SmolVLA/pi0/pi05 | Yes |

## 8. Unverified / open items

- walnut_sensei's own videos/settings: no web results for the handle; numbers (7 days -> 10 h) not checked against a source.
- Actual pi05/smolvla inference latency and training throughput on GB10 with LeRobot 0.7 (only a v0.6 SmolVLA training anchor exists).
- torch.compile on sm_121; GR00T decord path on aarch64; placo on aarch64.
- Whether `DatasetConfig.repo_id` still accepts a list.
- Recommended STS3215 `Acceleration` values / units.
