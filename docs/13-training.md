# 13. Train a policy

This chapter trains the first policy for stage 1: ACT, a small model that learns from scratch and is the standard first policy for this arm. Larger pretrained models come in [chapter 16](16-roadmap.md), once ACT gives you a baseline to compare against.

## Where to train

The dataset is on the Hub, so any machine with LeRobot 0.7.0 can train on it. Pick by model size:

| Machine | Good for | Notes |
| --- | --- | --- |
| DGX Spark | ACT, first runs | The robot host. 128 GB of memory, but per training step several times slower than a large desktop GPU. Fine for ACT; train overnight while you are not recording. |
| Desktop PC with a large GPU (for example an RTX 5090) | ACT, SmolVLA, LoRA fine-tuning of larger models | The fastest turnaround for small and medium models. Needs Linux (or WSL2) and the same installation as chapter 2. |
| B300 nodes or Slurm cluster | Full fine-tuning of large VLAs, many runs in parallel | See [Train on the cluster](#train-on-the-cluster) below. |

Use **the same LeRobot version** on every machine. A checkpoint trained with one version may not load in another.

To set up a second training machine, follow chapter 2 from "Install uv" to "Verify the installation", then install the training extras:

```bash
uv pip install 'lerobot[training]==0.7.0'
hf auth login
```

## How many steps

A step processes one batch of frames. The useful number of steps depends on the dataset size:

- **Frames** = episodes × average episode length in seconds × 30. For 60 episodes of about 25 seconds: 60 × 25 × 30 = 45,000 frames.
- **Steps per pass** over the data = frames ÷ batch size. With batch size 8: about 5,600 steps.
- Imitation learning usually stops improving after 5 to 10 passes, according to the LeRobot hardware guide. For this dataset that is 30,000 to 55,000 steps.

Start with **50,000 steps** and save a checkpoint every 10,000. The loss curve flattens long before the policy stops getting better on the real arm, so evaluate two or three checkpoints ([chapter 14](14-evaluation.md)) instead of trusting the loss.

## Train ACT

```bash
source ~/so101-guide/env.sh
lerobot-train \
    --dataset.repo_id=${HF_USER}/so101-sort-s1-train-v1 \
    --policy.type=act \
    --policy.device=cuda \
    --policy.repo_id=${HF_USER}/act-so101-sort-s1-v1 \
    --output_dir=outputs/train/act-so101-sort-s1-v1 \
    --job_name=act-so101-sort-s1-v1 \
    --batch_size=8 \
    --steps=50000 \
    --save_freq=10000 \
    --trackio.enable=true
```

| Option | Meaning |
| --- | --- |
| `--policy.type=act` | ACT with its default settings: chunks of 100 actions, ResNet-18 image encoder |
| `--policy.repo_id` | The trained policy is uploaded here when the run finishes |
| `--output_dir` | Local folder for checkpoints and logs; must not exist yet |
| `--save_freq` | Save a checkpoint every N steps |
| `--trackio.enable=true` | Log loss and learning rate to Trackio, a local dashboard |

Name the policy after the dataset version it was trained on. With several versions and several policies, that is the only way to keep track.

**Watch the run:** the terminal prints the loss every 200 steps. For the dashboard, run `trackio show` in a second terminal and open the address it prints.

**Checkpoints** land in `outputs/train/act-so101-sort-s1-v1/checkpoints/010000/pretrained_model/` and so on; `checkpoints/last/` points to the newest. Each `pretrained_model` folder can be loaded by `lerobot-rollout` directly.

### Resume an interrupted run

```bash
lerobot-train \
    --config_path=outputs/train/act-so101-sort-s1-v1/checkpoints/last/pretrained_model/train_config.json \
    --resume=true
```

The run continues from the last checkpoint, with the same settings. Anything after that checkpoint is lost, which is why `--save_freq` should not be too large for long runs.

### If training is slow

- `lerobot-info` must show CUDA support. A run on the CPU is many times slower.
- The dataset videos are decoded by `torchcodec`. Check that it is installed: `python -c "import torchcodec; print(torchcodec.__version__)"`. Without it LeRobot falls back to a much slower decoder.
- Do not train on the Spark while recording on it; both compete for the same machine.

## Get the policy to the robot

When the run finishes, the final checkpoint is uploaded to `--policy.repo_id`. The Spark loads it from there by name. To try an intermediate checkpoint from another machine, copy its `pretrained_model` folder to the Spark, for example with `rsync`, or upload it:

```bash
hf upload ${HF_USER}/act-so101-sort-s1-v1-step30k \
    outputs/train/act-so101-sort-s1-v1/checkpoints/030000/pretrained_model --private
```

## Train on the cluster

The data flow stays the same; only the training command moves:

1. Record on the Spark and merge the dataset on the Hub.
2. On the cluster, install the same LeRobot version and run the same `lerobot-train` command inside a batch job.
3. The job uploads the policy to the Hub; the Spark runs it.

A minimal job script for one GPU:

```bash
#!/usr/bin/env bash
#SBATCH --job-name=act-so101
#SBATCH --gpus=1
#SBATCH --cpus-per-task=16
#SBATCH --time=12:00:00
#SBATCH --output=%x-%j.log

source ~/so101-guide/.venv/bin/activate
lerobot-train \
    --dataset.repo_id=${HF_USER}/so101-sort-s1-train-v1 \
    --policy.type=act \
    --policy.device=cuda \
    --policy.repo_id=${HF_USER}/act-so101-sort-s1-v1 \
    --output_dir=outputs/train/act-so101-sort-s1-v1-${SLURM_JOB_ID} \
    --job_name=act-so101-sort-s1-v1 \
    --batch_size=8 --steps=50000 --save_freq=10000 \
    --num_workers=12
```

Points to clarify before the first cluster run:

- **Internet access:** if compute nodes cannot reach the Hub, download the dataset on a login node first (`hf download ${HF_USER}/so101-sort-s1-train-v1 --repo-type dataset`) and set `HF_HUB_OFFLINE=1` in the job.
- **Logging:** `--trackio.enable=true` writes to the node's local disk; pass `--trackio.space_id=${HF_USER}/<space>` to log to a Hub Space instead.
- **Several GPUs** only pay off for the large models; ACT trains well on one. The setup for multi-GPU runs is in [chapter 16](16-roadmap.md).

## Checklist

- [ ] Steps calculated from the number of frames in your dataset
- [ ] ACT run finished, or resumed to the end
- [ ] Policy uploaded as `act-so101-sort-s1-v1`
- [ ] Run noted in the lab notebook: dataset version, steps, time, machine
