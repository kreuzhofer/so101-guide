# 15. Improve the policy

The first policy fails in specific, repeatable ways. This chapter turns those failures into the next dataset: targeted episodes, corrections recorded while the policy runs, and a retraining loop. It ends with the move from stage 1 to stage 2.

## The loop

1. **Test** the current policy with the fixed test from chapter 14.
2. **Find the most frequent failure** in the failure codes.
3. **Find out why** it fails there (see below).
4. **Add data** for exactly that situation: new demonstrations, corrections, or both.
5. **Merge** into the next dataset version and **train** again.
6. Back to 1. Change one thing per round, so you know what helped.

In published SO-101 projects, every large improvement came from this loop, not from tuning the model.

## Find out why it fails

Look at the recorded test runs and ask what is different about the failing trials:

| Pattern | Likely reason | What to add |
| --- | --- | --- |
| Fails at the edges of the object zone | Few demonstrations there | Episodes starting at the edges |
| Grabs a distractor that stands close to a target | Few demonstrations with that arrangement | "Target and distractor" episodes with small gaps |
| Reaches for something that is not there (`ghost`) | No episodes where the right action is to stay home | More "distractors only" and "empty table" episodes |
| Freezes when the wrist camera loses the object | The object is hidden by the gripper just before grasping | Approach from a slightly higher angle in the demonstrations; check the top camera sees the grasp |
| Works in daylight, fails in the evening (or the reverse) | Light not varied enough | Episodes in the weaker light condition |
| Hesitates at one moment in every trial | Your demonstrations hesitate there too | Re-record that kind of episode without the pause |
| Lifts the object, then drops it (`drop`) | Grip, not the policy | Gripper upgrade (chapter 10) or a firmer closing in the demonstrations |

**Count before you record.** Estimate how many training frames show the failing situation. One builder found that the case his policy failed on made up only 2 % of the frames in his dataset; adding episodes for it fixed the failure. If a situation is rare in the data, the policy treats it as noise.

## Add targeted demonstrations

Record a session as in chapter 12, with the same task text, but only for the weak situations. 10 to 20 episodes per failure type is a good first dose. Keep the totals per episode type in mind: if you add 20 "target and distractor" episodes, the policy shifts towards that behaviour everywhere.

## Record corrections while the policy runs

Some failures only appear while the policy is acting: it drifts into a state you never demonstrated, and it has no idea how to get out. For these, let the policy run and take over with the leader arm when it is about to fail. LeRobot records only your corrections. This is called DAgger or human-in-the-loop collection.

The SO-101 leader is suitable because its servos can be powered: when you pause the policy, the leader moves to the follower's pose, so the handover is smooth.

```bash
source ~/so101-guide/env.sh
lerobot-rollout \
    --strategy.type=dagger \
    --policy.path=${HF_USER}/act-so101-sort-s1-v1 \
    --robot.type=so101_follower \
    --robot.port=$FOLLOWER_PORT \
    --robot.id=$FOLLOWER_ID \
    --robot.cameras="$CAMERAS" \
    --teleop.type=so101_leader \
    --teleop.port=$LEADER_PORT \
    --teleop.id=$LEADER_ID \
    --dataset.repo_id=${HF_USER}/so101-sort-s1-hil \
    --dataset.single_task="Put the red cube and the blue cylinder into the white bucket" \
    --dataset.private=true \
    --strategy.num_episodes=20 \
    --device=cuda
```

| Key | Action |
| --- | --- |
| `Space` | Pause the policy; the follower holds and the leader moves to match it. Press again to give control back to the policy. |
| `Tab` | While paused: start your correction; press again to end it. Only these segments are recorded. |
| `Enter` | Upload the corrections recorded so far |
| `Esc` | Stop the session |

**How to correct well:**

- Intervene **before** the mistake becomes irreversible, not after the object has fallen.
- First bring the arm back to a familiar state, then finish the current step cleanly.
- Move as you did in the demonstrations: smoothly, no extra movements.

Each correction becomes one episode. The dataset name gets a date and time suffix, as with `lerobot-record`.

## Merge and train again

The correction dataset has an extra column, `intervention`, that marks the corrected frames. Remove it, then merge everything into the next version:

```bash
lerobot-edit-dataset \
    --repo_id ${HF_USER}/so101-sort-s1-hil_20261210_201500 \
    --new_repo_id ${HF_USER}/so101-sort-s1-hil-1 \
    --operation.type remove_feature \
    --operation.feature_names "['intervention']"

lerobot-edit-dataset \
    --new_repo_id ${HF_USER}/so101-sort-s1-train-v2 \
    --operation.type merge \
    --operation.repo_ids "['${HF_USER}/so101-sort-s1-train-v1', '${HF_USER}/so101-sort-s1-targeted-1', '${HF_USER}/so101-sort-s1-hil-1']" \
    --push_to_hub true
```

Then train. Two ways, both valid:

- **Fine-tune** the previous policy on the new version: faster, usually 20,000 steps are enough.
  ```bash
  lerobot-train \
      --dataset.repo_id=${HF_USER}/so101-sort-s1-train-v2 \
      --policy.path=${HF_USER}/act-so101-sort-s1-v1 \
      --policy.repo_id=${HF_USER}/act-so101-sort-s1-v2 \
      --output_dir=outputs/train/act-so101-sort-s1-v2 \
      --job_name=act-so101-sort-s1-v2 \
      --steps=20000 --save_freq=5000
  ```
- **Train from scratch** on the new version with the command from chapter 13: slower, but the result does not depend on the history of earlier runs. Do this every few rounds, and whenever you deleted episodes.

Test the new policy with the same 30 trials and compare with the previous row in your notebook.

## When stage 1 is done

Move on when the policy passes about 25 of 30 trials, including the distractors-only scenes, in both light conditions.

**Stage 2** (cube into the white bucket, cylinder into the black bucket) is a new task with a new task text:

```text
Put the red cube into the white bucket and the blue cylinder into the black bucket
```

- Record a new dataset with the episode plan from chapter 12, now with each target going to its own bucket. About 60 episodes again.
- Do **not** mix stage 1 and stage 2 episodes in one dataset for ACT. ACT ignores the task text, so it would see the cylinder go to both buckets and learn neither.
- Train a new ACT policy from scratch, and extend the test set: in the full scene, both buckets now count.
- Watch for one-sided mix-ups: one object regularly ending in the other's bucket. Balance the episodes per object and add targeted episodes for the side that fails.

Mixing several tasks in one dataset, selected by the instruction, needs a language-conditioned policy. That is the subject of [chapter 16](16-roadmap.md).

## Checklist

- [ ] Most frequent failure identified from the failure codes
- [ ] Targeted episodes recorded for it
- [ ] DAgger session recorded, `intervention` column removed
- [ ] Merged into `so101-sort-s1-train-v2`, policy v2 trained and tested
- [ ] Stage 1 passes 25 of 30; stage 2 dataset started
