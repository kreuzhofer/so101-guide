# 16. Roadmap: larger models, simulation and video generation

Chapters 11 to 15 give you a measured ACT baseline and a loop to improve it. This chapter maps the next steps: pretrained vision-language-action models (VLAs), and NVIDIA's tools for producing training data without teleoperating every episode. Each step is worth doing only if it beats the baseline on the fixed test from chapter 14.

!!! warning "A plan, not yet a walkthrough"
    The steps below are assembled from the LeRobot 0.7 source and documentation, NVIDIA's documentation and published SO-101 projects. They have not been run with this guide's setup yet. They will be turned into full chapters as results come in.

## The order

| Step | What | Why | Runs on |
| --- | --- | --- | --- |
| 1 | Image augmentation for ACT | Robustness to light changes, almost free | Any GPU |
| 2 | SmolVLA or pi0.5 fine-tuning | Language: one policy for several tasks, chosen by instruction | RTX 5090 PC, B300 |
| 3 | Smooth VLA motion with real-time chunking | VLAs pause between chunks without it | Spark (inference) |
| 4 | Target hint in the image | Stops "grabs the wrong object" when language alone is not enough | Spark |
| 5 | GR00T N1.7 | NVIDIA's robot foundation model, as a comparison | B300 for training |
| 6 | Simulation with Isaac Lab and LeIsaac | Demonstrations without the real arm, many variations | RTX 5090 PC |
| 7 | Demonstration multiplication with Isaac Lab Mimic | A few human demonstrations become hundreds | RTX 5090 PC |
| 8 | Video generation with NVIDIA Cosmos | New lighting and backgrounds for existing episodes; later new episodes | B300 cluster |

## 1. Image augmentation

LeRobot can vary brightness, contrast, saturation, hue and sharpness of the training images on the fly. It costs nothing to record and helps against the light changes that break many policies:

```bash
lerobot-train ... --dataset.image_transforms.enable=true
```

Compare against the policy trained without it, on the same test, including the evening trials.

## 2. Language-conditioned policies

ACT ignores the task text. A VLA reads it, so one policy can do stage 1, stage 2 and variants, selected by the instruction ("put only the cube away"). Two candidates in LeRobot 0.7:

| Policy | Size | Start from | Extra |
| --- | --- | --- | --- |
| SmolVLA | 450 M parameters | `lerobot/smolvla_base` | `lerobot[smolvla]` |
| pi0.5 | about 3 B parameters | `lerobot/pi05_base` | `lerobot[pi,peft]` |

**Data for language:** record each task under its own task text and merge them. Keep the episode counts per task equal: with uneven counts, the larger task leaks into the smaller one. Then test with each instruction separately, and with a nonsense instruction. A policy that does the same thing for every instruction has not learned language.

**pi0.5 with LoRA** is the recipe that worked best in a published SO-101 project (two tasks, near-perfect on 50 trials). LoRA trains small adapter matrices instead of the whole model. The settings from that project, as LeRobot 0.7 flags:

```bash
lerobot-train \
    --dataset.repo_id=${HF_USER}/so101-sort-multitask-v1 \
    --policy.type=pi05 \
    --policy.pretrained_path=lerobot/pi05_base \
    --policy.dtype=bfloat16 \
    --policy.gradient_checkpointing=true \
    --peft.method_type=LORA \
    --peft.r=32 \
    --peft.lora_alpha=32 \
    --peft.target_modules='.+\.(language_model|gemma_expert)\..+\.(self_attn\.(q|k|v|o)_proj|mlp\.(gate|up|down)_proj)' \
    --peft.full_training_modules='["action_in_proj","action_out_proj","time_mlp_in","time_mlp_out"]' \
    --policy.optimizer_lr=2.5e-4 \
    --policy.scheduler_decay_steps=10000 \
    --batch_size=16 \
    --steps=10000 \
    --policy.device=cuda \
    --policy.repo_id=${HF_USER}/pi05-lora-so101-sort-v1 \
    --output_dir=outputs/train/pi05-lora-so101-sort-v1
```

- LeRobot's default LoRA targets for pi0.5 cover only part of the action expert. The project above adapted the attention and feed-forward layers of both the language model and the action expert, and trained the action and time projections fully; the two `--peft` lines do the same. The image encoder stays frozen. Whether that matters for this task is one of the things to test.
- pi0.5 needs the gated PaliGemma tokenizer: accept its licence on Hugging Face once. It normalises with quantile statistics; if the dataset lacks them, training stops with an error, and `lerobot-edit-dataset --operation.type recompute_stats` adds them.
- Check the policy's documentation for the camera names it expects; `--rename_map` maps yours to them.
- Training time: the Spark has the memory for pi0.5 but computes several times slower than a data-centre GPU. LoRA runs fit overnight on a large desktop GPU; full fine-tuning belongs on the B300 nodes.

**Several GPUs** (B300 nodes) are launched like this; each GPU processes its own batch, so the effective batch size multiplies:

```bash
torchrun --nproc-per-node=8 $(which lerobot-train) ...same options...
```

## 3. Real-time chunking

A VLA needs tens to hundreds of milliseconds per prediction. Without help, the arm stops at the end of each chunk while the next one is computed. Real-time chunking (RTC) computes the next chunk while the current one runs and blends them. In LeRobot 0.7 it is a run-time option for pi0, pi0.5 and SmolVLA, and runs locally on the Spark:

```bash
lerobot-rollout ... --inference.type=rtc \
    --inference.rtc.execution_horizon=10 \
    --inference.rtc.max_guidance_weight=10.0
```

In the published project, RTC raised the effective control rate from about 13 Hz to about 20 Hz and removed the pauses. The separate policy server is not needed when arms, cameras and GPU are on the same machine.

## 4. Target hint in the image

The same project fixed its last wrong-object grasps with a trick: a small object detector (YOLO) finds the requested object, and a green box is drawn around it into the fixed camera's image, during training and at run time alike. The policy learns to go for the boxed object. It only worked together with LoRA fine-tuning.

LeRobot has no built-in step for this. It needs a custom image processing step that runs identically when baking the boxes into the training videos and live during rollout. Worth building only if wrong-object failures remain after steps 2 and 3.

## 5. GR00T N1.7

NVIDIA's open robot foundation model is available in LeRobot 0.7 as `--policy.type=groot` (extra `lerobot[groot]`), starting from `nvidia/GR00T-N1.7-3B`. Inference fits on the Spark; fine-tuning is better done on the B300 nodes. Train it on the same dataset as the other policies and compare on the same test.

## 6. Simulation

| Tool | What it does | Status for this setup |
| --- | --- | --- |
| Isaac Sim 6.2 and Isaac Lab 3.0 | NVIDIA's robot simulator and learning framework | Officially supported on the DGX Spark. Not on B300 GPUs, which lack the ray-tracing cores Isaac Sim needs. |
| [LeIsaac](https://github.com/LightwheelAI/leisaac) | SO-101 tasks in Isaac Lab. You teleoperate the simulated arm with your **real leader arm** and record directly into LeRobot's dataset format. | Pins older versions (Isaac Sim 5.1, Isaac Lab 2.3, LeRobot 0.4). Runs on an x86 PC with an RTX GPU, such as the RTX 5090 PC; untested on the Spark. Keep it in its own Python environment. |

Simulation pays off once the simulated scene matches the real one closely: the same objects, buckets, table colour, camera positions and light. The task kit's STEP files are a starting point for building that scene.

## 7. Demonstration multiplication

Isaac Lab Mimic takes about ten human demonstrations in simulation and generates hundreds of variations by moving objects and adapting the recorded motion. LeIsaac includes a Mimic workflow for a cube-lifting task. Sim data is then mixed with real data for training ("co-training"), and the real test decides whether it helped.

## 8. Video generation with Cosmos

NVIDIA Cosmos models generate and transform robot videos:

- **Augmentation:** re-render existing episodes with different lighting, textures and backgrounds. The robot motion stays the same, so the recorded actions remain valid. This is the realistic first use.
- **New episodes:** generate videos of the arm doing new tasks and label the actions with an inverse dynamics model (NVIDIA's GR00T-Dreams blueprint). This is research-grade.

The models are large: one Cosmos model ran out of memory on a DGX Spark and froze it. Plan this work for the B300 cluster. LeRobot records video as AV1 by default, while the Cosmos pipelines expect H.264; re-encode with `lerobot-edit-dataset --operation.type reencode_videos` first.

## Where things run

| Machine | Role |
| --- | --- |
| DGX Spark | Robot host: recording, rollout, DAgger, RTC inference, ACT training |
| RTX 5090 PC | SmolVLA and LoRA training, LeIsaac and Isaac Lab |
| B300 nodes and Slurm cluster | Full VLA and GR00T fine-tuning, parameter sweeps, Cosmos |
| Spare DGX Sparks | Parallel evaluation or Isaac Sim experiments |
