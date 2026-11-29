# Command reference

Every command of this guide on one page. All of them assume that the environment is loaded:

```bash
source ~/so101-guide/env.sh
```

## Settings

| Variable | Value in this guide | Meaning |
| --- | --- | --- |
| `FOLLOWER_PORT` | `/dev/so101_follower` | Fixed device name of the follower board |
| `LEADER_PORT` | `/dev/so101_leader` | Fixed device name of the leader board |
| `FOLLOWER_ID` | `follower_01` | Name of the follower's calibration |
| `LEADER_ID` | `leader_01` | Name of the leader's calibration |
| `WRIST_CAM`, `TOP_CAM`, `SIDE_CAM` | set in `env.local.sh` | Stable `/dev/v4l/by-path/…` names of the three cameras |
| `CAM_WIDTH`, `CAM_HEIGHT`, `CAM_FPS` | `640`, `480`, `30` | Camera mode |
| `CAMERAS` | built by [`env.sh`](https://github.com/kreuzhofer/so101-guide/blob/main/env.sh) | The camera set passed to `--robot.cameras` |
| `HF_USER` | set in `env.local.sh` | Your Hugging Face user name |

## Joints and IDs

| ID | Joint | Leader gear ratio | Follower gear ratio |
| --- | --- | --- | --- |
| <span class="id">1</span> | `shoulder_pan` | <span class="gear">1 / 191</span> | <span class="gear">1 / 345</span> |
| <span class="id">2</span> | `shoulder_lift` | <span class="gear">1 / 345</span> | <span class="gear">1 / 345</span> |
| <span class="id">3</span> | `elbow_flex` | <span class="gear">1 / 191</span> | <span class="gear">1 / 345</span> |
| <span class="id">4</span> | `wrist_flex` | <span class="gear">1 / 147</span> | <span class="gear">1 / 345</span> |
| <span class="id">5</span> | `wrist_roll` | <span class="gear">1 / 147</span> | <span class="gear">1 / 345</span> |
| <span class="id">6</span> | `gripper` | <span class="gear">1 / 147</span> | <span class="gear">1 / 345</span> |

## System

```bash
# Version, GPU and ffmpeg in one report
lerobot-info

# Which port belongs to which board
lerobot-find-port

# Do the fixed names exist?
ls -l $FOLLOWER_PORT $LEADER_PORT
```

## Servo IDs

One servo connected at a time, in the order gripper to shoulder pan.

```bash
lerobot-setup-motors --robot.type=so101_follower --robot.port=$FOLLOWER_PORT
```

```bash
lerobot-setup-motors --teleop.type=so101_leader --teleop.port=$LEADER_PORT
```

## Calibration

```bash
lerobot-calibrate --robot.type=so101_follower --robot.port=$FOLLOWER_PORT --robot.id=$FOLLOWER_ID
```

```bash
lerobot-calibrate --teleop.type=so101_leader --teleop.port=$LEADER_PORT --teleop.id=$LEADER_ID
```

```bash
# Back up the calibration files
cp -r ~/.cache/huggingface/lerobot/calibration/* ~/so101-guide/calibration-backup/
```

## Follow-me

```bash
~/so101-guide/follow-me.sh
```

```bash
# The full command behind the script
lerobot-teleoperate \
    --robot.type=so101_follower --robot.port=$FOLLOWER_PORT --robot.id=$FOLLOWER_ID \
    --teleop.type=so101_leader --teleop.port=$LEADER_PORT --teleop.id=$LEADER_ID
```

| Option | Effect |
| --- | --- |
| `--robot.max_relative_target=3` | Limit movement per step |
| `--fps=30` | Lower the loop rate from 60 |
| `--teleop_time_s=120` | Stop after 120 seconds |
| `--display_data=true` | Live view in Rerun |

## Cameras

```bash
lerobot-find-cameras opencv
ls -l /dev/v4l/by-path/
echo "$CAMERAS"
```

## Recording

```bash
lerobot-record     --robot.type=so101_follower --robot.port=$FOLLOWER_PORT --robot.id=$FOLLOWER_ID     --robot.cameras="$CAMERAS"     --teleop.type=so101_leader --teleop.port=$LEADER_PORT --teleop.id=$LEADER_ID     --dataset.repo_id=${HF_USER}/so101-sort-s1     --dataset.single_task="Put the red cube and the blue cylinder into the white bucket"     --dataset.num_episodes=20 --dataset.episode_time_s=40 --dataset.reset_time_s=15     --dataset.private=true --dataset.streaming_encoding=true --dataset.encoder_threads=2     --display_data=true
```

| Key | Action |
| --- | --- |
| `→` or `n` | End the episode |
| `←` or `r` | Record the episode again |
| `Esc` or `q` | Stop and save |

## Datasets

```bash
# Look at an episode
lerobot-dataset-viz --repo-id ${HF_USER}/<dataset> --episode-index 0

# Delete episodes
lerobot-edit-dataset --repo_id ${HF_USER}/<dataset>     --operation.type delete_episodes --operation.episode_indices "[3, 17]" --push_to_hub true

# Merge sessions into a versioned training set
lerobot-edit-dataset --new_repo_id ${HF_USER}/so101-sort-s1-train-v1     --operation.type merge --operation.repo_ids "['${HF_USER}/<session1>', '${HF_USER}/<session2>']"     --push_to_hub true

# Remove the DAgger intervention column before merging corrections
lerobot-edit-dataset --repo_id ${HF_USER}/<hil-dataset> --new_repo_id ${HF_USER}/<hil-clean>     --operation.type remove_feature --operation.feature_names "['intervention']"
```

## Training

```bash
lerobot-train     --dataset.repo_id=${HF_USER}/so101-sort-s1-train-v1     --policy.type=act --policy.device=cuda     --policy.repo_id=${HF_USER}/act-so101-sort-s1-v1     --output_dir=outputs/train/act-so101-sort-s1-v1 --job_name=act-so101-sort-s1-v1     --batch_size=8 --steps=50000 --save_freq=10000 --trackio.enable=true
```

```bash
# Resume
lerobot-train --config_path=outputs/train/<run>/checkpoints/last/pretrained_model/train_config.json --resume=true
```

## Running a policy

```bash
lerobot-rollout --strategy.type=base     --policy.path=${HF_USER}/act-so101-sort-s1-v1     --robot.type=so101_follower --robot.port=$FOLLOWER_PORT --robot.id=$FOLLOWER_ID     --robot.cameras="$CAMERAS"     --task="Put the red cube and the blue cylinder into the white bucket"     --duration=60 --device=cuda
```

| Strategy | Use |
| --- | --- |
| `base` | Run the policy, record nothing |
| `episodic` | Run episode by episode with resets, record test runs |
| `dagger` | Run the policy and record your corrections with the leader arm (`Space` pause, `Tab` correct) |

| Option | Effect |
| --- | --- |
| `--policy.temporal_ensemble_coeff=0.01 --policy.n_action_steps=1` | ACT temporal ensembling |
| `--interpolation_multiplier=2` | Two servo commands per policy action |
| `--robot.max_relative_target=5` | Limit movement per step |
| `--robot.position_p_coefficient=12` | Softer servo position control |
| `--inference.type=rtc` | Real-time chunking for SmolVLA, pi0, pi0.5 |

## Files and folders

| Path | Content |
| --- | --- |
| [`~/so101-guide/`](https://github.com/kreuzhofer/so101-guide) | Clone of this guide's repository |
| `~/so101-guide/.venv/` | Python environment with LeRobot 0.7.0, not tracked by git |
| [`~/so101-guide/env.sh`](https://github.com/kreuzhofer/so101-guide/blob/main/env.sh) | Activates the environment and sets the four variables |
| `~/so101-guide/env.local.sh` | Optional local overrides, not tracked by git |
| [`~/so101-guide/follow-me.sh`](https://github.com/kreuzhofer/so101-guide/blob/main/follow-me.sh) | Demo script |
| [`~/so101-guide/hardware/`](https://github.com/kreuzhofer/so101-guide/tree/main/hardware) | Printable gripper pads and task kit, with sources |
| [`~/so101-guide/lab/`](https://github.com/kreuzhofer/so101-guide/tree/main/lab) | Lab notebook: research notes and run logs, not part of the site |
| `~/so101-guide/outputs/train/` | Training runs and checkpoints, not tracked by git |
| `~/.cache/huggingface/lerobot/<user>/<dataset>/` | Local copies of datasets |
| `~/so101-guide/calibration-backup/` | Copy of the calibration files, not tracked by git |
| `/etc/udev/rules.d/99-so101.rules` | Fixed device names |
| `~/.cache/huggingface/lerobot/calibration/` | Calibration files used by LeRobot |

## Sources

- [LeRobot SO-101 tutorial](https://huggingface.co/docs/lerobot/so101)
- [LeRobot installation](https://huggingface.co/docs/lerobot/installation)
- [SO-ARM100 hardware repository](https://github.com/TheRobotStudio/SO-ARM100)
- [LeRobot source code](https://github.com/huggingface/lerobot)
- [LeRobot cheat sheet](https://huggingface.co/docs/lerobot/cheat-sheet): recording, training and rollout commands
- [Human-in-the-loop data collection](https://huggingface.co/docs/lerobot/hil_data_collection)
- [Using dataset tools](https://huggingface.co/docs/lerobot/using_dataset_tools)
