# 14. Run and evaluate

Run the trained policy on the follower, measure how often it succeeds with a fixed test, and make its motion smooth. In LeRobot 0.7 all of this goes through `lerobot-rollout`; `lerobot-record` no longer runs policies.

## Safety for the first runs

- Clamp the follower and clear its reach, as in chapter 7.
- Keep a hand near the follower's power plug.
- The follower goes limp when the program ends. Stop it with the arm low or hold it.
- For the very first run, limit the movement per step with `--robot.max_relative_target=5`. Remove the limit once the policy behaves.

## First run

```bash
source ~/so101-guide/env.sh
lerobot-rollout \
    --strategy.type=base \
    --policy.path=${HF_USER}/act-so101-sort-s1-v1 \
    --robot.type=so101_follower \
    --robot.port=$FOLLOWER_PORT \
    --robot.id=$FOLLOWER_ID \
    --robot.cameras="$CAMERAS" \
    --robot.max_relative_target=5 \
    --task="Put the red cube and the blue cylinder into the white bucket" \
    --duration=60 \
    --device=cuda \
    --display_data=true
```

| Option | Meaning |
| --- | --- |
| `--strategy.type=base` | Run the policy, record nothing |
| `--policy.path` | A Hub name or a local `pretrained_model` folder |
| `--robot.cameras` | Must be the same cameras, names and resolution as in the dataset |
| `--task` | The task text. ACT ignores it; language-conditioned policies need the exact text from training |
| `--duration` | Stop after this many seconds; 0 runs until `Ctrl+C` |

Use the same robot ID as during recording, so the same calibration is loaded.

## A fixed test

"It worked a few times" is not a measurement. Run the same test after every training run, so that runs can be compared.

**The test set:** 30 trials, written down once and reused.

| Trials | Scene |
| --- | --- |
| 10 | One target alone, at 10 different spots of the object zone |
| 10 | One target and one distractor |
| 6 | Full scene: both targets and both distractors |
| 4 | Distractors only: the arm must stay home |

Mark the spots on a sheet or photograph each scene, so the next test uses exactly the same ones. Run the tests at least partly in the evening light too.

**Scoring per trial:**

| Result | Counts as |
| --- | --- |
| All targets in the white bucket, no distractor moved, within 60 seconds | Success |
| Distractors-only scene: the arm stayed home for 30 seconds | Success |
| Anything else | Failure, with one of the reasons below |

**Failure reasons:** write one per failed trial.

| Code | Failure |
| --- | --- |
| `wrong` | Grabbed or moved a distractor |
| `miss` | Closed the gripper next to the object |
| `drop` | Lifted the object and lost it |
| `place` | Released it beside the bucket |
| `freeze` | Stopped moving, or oscillated in place |
| `ghost` | Reached for something that is not there |
| `crash` | Hit the bucket, the table or itself |
| `timeout` | Still working after 60 seconds |

The failure counts tell you what to record next ([chapter 15](15-improving.md)). The success rate alone does not.

### Record the test runs

To keep video of every trial, use the episodic strategy. It runs the policy for one episode at a time and gives you a reset phase in between, with the leader arm in control:

```bash
lerobot-rollout \
    --strategy.type=episodic \
    --policy.path=${HF_USER}/act-so101-sort-s1-v1 \
    --robot.type=so101_follower \
    --robot.port=$FOLLOWER_PORT \
    --robot.id=$FOLLOWER_ID \
    --robot.cameras="$CAMERAS" \
    --teleop.type=so101_leader \
    --teleop.port=$LEADER_PORT \
    --teleop.id=$LEADER_ID \
    --dataset.repo_id=${HF_USER}/eval-act-so101-sort-s1-v1 \
    --dataset.single_task="Put the red cube and the blue cylinder into the white bucket" \
    --dataset.num_episodes=30 \
    --dataset.episode_time_s=60 \
    --dataset.reset_time_s=20 \
    --dataset.private=true \
    --device=cuda
```

`→` ends an episode early (for example after a clear success), `←` discards and repeats it, `Esc` stops. Write the result of each trial on your sheet as you go; the recordings let you look at failures again later.

Keep evaluation datasets separate from training data. They show the policy's behaviour, not yours.

## Compare checkpoints

Run the test for two or three checkpoints of the same training run, for example after 30,000 and 50,000 steps:

```bash
--policy.path=outputs/train/act-so101-sort-s1-v1/checkpoints/030000/pretrained_model
```

Keep the best one. A later checkpoint is not automatically better.

## Make the motion smooth

ACT predicts chunks of 100 actions and executes all of them before it looks at the cameras again. That shows as a small jerk every few seconds and slow reactions. These options change the behaviour at run time, without training again; try them one at a time and test again after each.

| Option | Effect | Cost |
| --- | --- | --- |
| `--policy.temporal_ensemble_coeff=0.01 --policy.n_action_steps=1` | ACT predicts at every step and averages the overlapping chunks. Smoother, reacts faster. | The model runs 30 times per second instead of every few seconds. Easy for the Spark's GPU, but needs a fast control loop. |
| `--interpolation_multiplier=2` | Sends two interpolated servo commands per policy action (60 Hz to the servos, policy at 30 Hz) | Slightly more USB traffic |
| `--robot.max_relative_target=5` | Caps the movement per step, so jumps between chunks become ramps | Fast movements lag behind |

Temporal ensembling is what made the biggest difference in published SO-101 experiments, but only once the whole loop (camera, model, servo command) fitted into the 33 ms of one frame. When the Spark runs the arms, cameras and model itself, it should; the rollout prints its loop rate every few seconds. If it stays well below 30 Hz, look for a slow camera first.

### Servo stiffness

If a joint shakes while holding still, the servo's position gain is too high for that joint. LeRobot sets the gain `P` to 16 for every joint (the factory default is 32). Lower it for the follower:

```bash
--robot.position_p_coefficient=12
```

The value applies to all joints. Lower values make the arm softer and slower to reach its target; try 12, then 8, and run the test again. Teleoperation and recording take the same option, so keep the value identical for recording and rollout.

## Write it down

For every test, note in the lab notebook: policy and checkpoint, dataset version, run-time options, success count out of 30, and the failure counts by code. Without this table you cannot tell later whether a change helped.

## Checklist

- [ ] First run with `max_relative_target` completed safely
- [ ] Test set of 30 scenes written down
- [ ] Baseline result for the ACT policy: successes and failure codes
- [ ] Temporal ensembling tried and compared
- [ ] Results in the lab notebook
