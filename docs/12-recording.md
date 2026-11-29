# 12. Record demonstrations

A policy copies your demonstrations, including their flaws. This chapter plans the episodes for stage 1, records them with the leader arm, and shows how to inspect, clean and combine the results.

## Install the training tools

```bash
source ~/so101-guide/env.sh
uv pip install 'lerobot[core_scripts,feetech,training,dataset_viz]==0.7.0'
```

`training` adds what `lerobot-train` needs; `dataset_viz` adds the episode viewer.

## Connect to the Hugging Face Hub

Datasets and trained policies are stored on the Hub, which makes them available to the training machines. Private repositories work.

```bash
hf auth login
HF_USER=$(NO_COLOR=1 hf auth whoami | awk -F': *' 'NR==1 {print $2}')
echo $HF_USER
```

To keep `HF_USER` in every terminal, add `export HF_USER=<your name>` to `env.local.sh`.

## What makes a good demonstration

Lessons from builders who trained this arm successfully:

- **Start and end every episode in the same home pose.** Pick a pose with the gripper raised above the object zone, and return there at the end.
- **Move smoothly and without pauses.** A habit such as pausing before closing the gripper ends up in the policy, which then hesitates at the same moment.
- **Use one strategy.** Decide on a rule, for example "nearest target first", and follow it in every episode. Mixed strategies confuse small policies.
- **Vary what the policy should ignore.** Object positions, orientations, which distractors are present, and the light should change from episode to episode. Your way of moving should not.
- **Record what should *not* happen.** Episodes where the right action is to stay home teach the policy not to grab at distractors, shadows or empty table. Without them, a policy reaches for "ghost objects".
- **Record recoveries.** A few episodes where a grasp slips and you grasp again teach the policy what to do after a mistake.

## The episode plan for stage 1

Task: *put the cube and the cylinder into the white bucket, leave the cross and the ring.* Record about 60 episodes for the first training run:

| Type | Scene at the start | What you do | Episodes |
| --- | --- | --- | --- |
| Single target | One cube or one cylinder | Put it in the bucket | 12 |
| Target and distractor | One target, one cross or ring nearby | Put the target in, leave the distractor | 12 |
| Full scene | Cube, cylinder, cross and ring | Put both targets in, nearest first | 16 |
| Distractors only | Cross and/or ring | Stay in the home pose for about 5 seconds | 6 |
| Empty table | Nothing | Stay in the home pose for about 5 seconds | 4 |
| Recovery | One target | Grasp badly on purpose, let it drop, grasp again, finish | 6 |
| Target taken away | One target | Start reaching; a helper removes the target; return home | 4 |

- **Spread the start positions** over the whole object zone. A simple way: divide the zone into a 3 × 3 grid and work through the cells in turn.
- **Rotate the objects** between episodes: the cube by a few degrees, the cylinder standing and, in a few episodes, lying.
- **Split by light:** record half of each type with daylight and half in the evening with only your lamps.
- **Keep the counts balanced.** If one type is much rarer than the others, the policy hardly learns it.

The plan for stage 2 has the same types, with each target going to its own bucket. [Chapter 15](15-improving.md) explains how to add episodes for the failures you will see.

## Record

One recording session, here 20 episodes:

```bash
source ~/so101-guide/env.sh
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=$FOLLOWER_PORT \
    --robot.id=$FOLLOWER_ID \
    --robot.cameras="$CAMERAS" \
    --teleop.type=so101_leader \
    --teleop.port=$LEADER_PORT \
    --teleop.id=$LEADER_ID \
    --display_data=true \
    --dataset.repo_id=${HF_USER}/so101-sort-s1 \
    --dataset.single_task="Put the red cube and the blue cylinder into the white bucket" \
    --dataset.num_episodes=20 \
    --dataset.episode_time_s=40 \
    --dataset.reset_time_s=15 \
    --dataset.private=true \
    --dataset.streaming_encoding=true \
    --dataset.encoder_threads=2
```

| Option | Meaning |
| --- | --- |
| `--dataset.repo_id` | Name on the Hub. LeRobot appends the date and time, for example `so101-sort-s1_20261201_143005`, so every session gets its own dataset. |
| `--dataset.single_task` | The task text stored with every episode. Keep it identical for all episodes of a stage. |
| `--dataset.episode_time_s` | Maximum length of an episode. End it earlier with the right arrow key. |
| `--dataset.reset_time_s` | Time to rearrange the scene between episodes. The arm stays under your control. |
| `--dataset.streaming_encoding` | Encode the video while recording, so saving an episode takes no time. |
| `--dataset.private` | Keep the dataset private on the Hub. |

The recording runs at 30 frames per second, the camera rate.

**Keyboard controls** (in the terminal, or anywhere on a desktop session):

| Key | Action |
| --- | --- |
| `→` or `n` | End the episode now and start the reset phase |
| `←` or `r` | Discard this episode and record it again |
| `Esc` or `q` | Stop the session; recorded episodes are saved and uploaded |

Over SSH, use the letters: arrow keys can arrive late or split.

**During the reset phase** put the scene for the next episode in place and bring the arm back to the home pose. Look at the episode list for the session so you always know which type comes next; a printed sheet with tick boxes works well.

### Continue a session

If a session stops early, continue the same dataset with its full stamped name and `--resume=true`:

```bash
lerobot-record \
    ... same options as above ... \
    --dataset.repo_id=${HF_USER}/so101-sort-s1_20261201_143005 \
    --resume=true
```

`--dataset.num_episodes` then counts the episodes to add.

## Inspect what you recorded

Look at a few episodes of every session before you train. Many training failures are visible in the data.

```bash
lerobot-dataset-viz \
    --repo-id ${HF_USER}/so101-sort-s1_20261201_143005 \
    --episode-index 0
```

The viewer shows the three camera streams and the joint values over time. Without a desktop, open the dataset in the browser at [huggingface.co/spaces/lerobot/visualize_dataset](https://huggingface.co/spaces/lerobot/visualize_dataset).

Check for:

- camera images that freeze, go black or tear (USB problems)
- an object outside every camera's view
- episodes that end before the task was finished
- long pauses or hesitations

## Remove bad episodes

```bash
lerobot-edit-dataset \
    --repo_id ${HF_USER}/so101-sort-s1_20261201_143005 \
    --operation.type delete_episodes \
    --operation.episode_indices "[3, 17]" \
    --push_to_hub true
```

Episode numbers start at 0. The remaining episodes are renumbered.

## Combine the sessions into one training set

Train on one dataset that combines all sessions of a stage. All parts must have the same cameras, frame rate and robot type.

```bash
lerobot-edit-dataset \
    --new_repo_id ${HF_USER}/so101-sort-s1-train-v1 \
    --operation.type merge \
    --operation.repo_ids "['${HF_USER}/so101-sort-s1_20261201_143005', '${HF_USER}/so101-sort-s1_20261202_190210', '${HF_USER}/so101-sort-s1_20261203_101500']" \
    --push_to_hub true
```

Give the merged dataset a version number (`-v1`, `-v2`, …). Each time you add episodes, merge into the next version, and note in the lab notebook which sessions went into which version. That way every trained policy can be traced back to its data.

## Checklist

- [ ] `hf auth whoami` shows your account
- [ ] Episode plan for stage 1 printed, with counts per type
- [ ] About 60 episodes recorded, half daylight, half evening
- [ ] A few episodes per session checked in the viewer
- [ ] Bad episodes deleted
- [ ] Sessions merged into `so101-sort-s1-train-v1` on the Hub
