# @walnut_sensei (Weike Shi) — SockBot build log: lessons for our SO-101 training

Sources: auto-caption transcripts of the 5 main videos and 1 short, captions of 7 further shorts (all of them are clips of the main videos, nothing new), video descriptions, chapter markers and the comment threads (including the creator's replies) from the `.info.json` files.

| ID | Video | Uploaded |
|---|---|---|
| `NrqvPdjd0AI` | Part 1: build, servo setup, Xbox controller | 2026-04-19 |
| `BsPEg23d7AU` | Part 2: tracked base, Wi-Fi teleop | 2026-05-05 |
| `KF4w0J4vhzg` | Part 3: ACT, failures, temporal ensembling | 2026-06-11 |
| `TCunnpNjGc4` | Short: "why did it do that" (ghost-sock fix) | 2026-06-20 |
| `U67Lpjivayw` | Part 4: pi0.5, 7 days to 10 h, RTC, two tasks, language | 2026-09-02 |
| `-7qtNagZCpY` | Part 5: wrong object, balanced data, YOLO box, DAgger, LoRA | 2026-11-02 |

Links given by the creator: code https://github.com/WeikeShi0730/lerobot-on-tracks (bill of materials in the README), datasets, models and YOLO weights https://huggingface.co/vicshi97 (final model: `vicshi97/pi05_policy_sock-garbage-merged_3.0_yolo_lora_10k`), tracked base on MakerWorld.

Timestamps are `mm:ss` into the given video and are approximate (from auto-captions). **[Stated]** = what the creator said in a video or comment. **[Interp]** = my own interpretation for our setup (LeRobot 0.7, DGX Spark, 3 USB cameras, static desk arm).

---

## 0. Their setup at a glance [Stated]

- SO-101 follower arm, STS3215 servos, **7.4 V version** chosen (lower torque than the 12 V version) (`NrqvPdjd0AI` 04:27–04:35).
- **2 cameras: wrist (on the claw) + base/front camera** for a wider floor view (`NrqvPdjd0AI` 05:52; `BsPEg23d7AU` 05:41; `KF4w0J4vhzg` 00:47).
- Arm control loop at **30 Hz** ("not even the default 50 Hz") (`KF4w0J4vhzg` 05:31).
- Raspberry Pi 5 on the robot only for I/O, with **no compute on the Pi**. In a comment: "you could use a smaller board, even an ESP32 ... but it needs all the USB ports (at least 2 cameras, 1 arm)" (`KF4w0J4vhzg` comments).
- Training and inference on a desktop PC with an **RTX 5070 Ti**, on Windows (`KF4w0J4vhzg` 02:00; `U67Lpjivayw` 09:50).
- Training stack: "training on the huggingface lerobot" (`TCunnpNjGc4` comment reply).
- Teleop: Xbox gamepad with preset poses (Parts 1–4), then a **Seeed SO-101 leader arm** (Part 5).

---

## 1. Hardware lessons

### Stated
- **Dead servo driver board out of the box.** He spent 2 days on servo ID registration (checked wiring, voltage, baud rate), and the board was dead on arrival. "If you're stuck here ... try swapping to a new board" (`NrqvPdjd0AI` 03:35–03:50).
- **Calibration:** set the arm to a neutral pose first, then push each joint to its limits. The 12-bit encoder maps 0–4095 to 360° (`NrqvPdjd0AI` 04:00–04:25).
- **Camera FPS too low at the default resolution.** He lowered the resolution to raise the FPS. You need to check the width/height/FPS that the camera-finder script reports (`NrqvPdjd0AI` 06:10–06:21).
- **Wiring safety:** disconnect GPIO/signal wires before working on LiPo power wiring, and use a common ground. He shorted the supply and killed GPIO pins (`BsPEg23d7AU` 01:30–01:50). (The Pi was later "killed" again and replaced, `U67Lpjivayw` ~00:40.)
- **Weak shoulder under load:** when the arm reached far, the shoulder servo could not lift. He found it by **plotting desired vs. actual shoulder position** and seeing a gap. He first suspected the power bank, but **the power cord was limiting the current** (`KF4w0J4vhzg` 10:52–11:28).
- **Gripper occludes the wrist camera** when the object is very close. He planned "see-through grippers" (`KF4w0J4vhzg` 10:25–10:32).
- **Flexible TPU gripper fingers (from Seeed) instead of printed PLA.** "The gripper has no idea how hard it's gripping. A stiff gripper could really mess up the motor. With PLA, you can see the red light is screaming at me" (the servo/board error LED) (`-7qtNagZCpY` 01:20–01:40).
- **Leader arm vs. Xbox controller:** "Compared with the gamepad teleoperation, the follower arm movement is way smoother with the leader arm, and the data quality is much higher ... a much better way if you want to get more serious about the data quality" (`-7qtNagZCpY` 02:55–03:30; short `Jn7yj7uxQKg`). Gamepad data used **presets** for the start pose (`KF4w0J4vhzg` 01:40), which later caused the "ghost sock" bias (see section 2).
- **A visual change after the hardware swap** (new TPU gripper visible in the wrist cam, new 3D-printed container on the back): the old model still scored **92% vs. 96%** before on the plain sock task (`-7qtNagZCpY` 02:35–02:42).
- **Comms:** observation round trip over Pi→PC TCP/Wi-Fi was about **65 ms**. Plugging the cameras and arm **directly into the PC over USB** brought it to **about 1.2 ms** (`KF4w0J4vhzg` 05:58–06:34). Later, **disabling Nagle's algorithm** (TCP_NODELAY) raised the control loop from **20 to 29 Hz** with a 30 Hz target (`-7qtNagZCpY` 06:13–06:25).
- Teleop over Wi-Fi had a 34 ms round trip and was "indistinguishable from wired" for **teleop** (`BsPEg23d7AU` ~00:55). Teleop latency is not the same as policy-loop latency.

### Comments (creator replies and useful viewer tips)
- The creator agreed that lights on the robot could reduce shadow false-positives. A viewer replied that "UVC camera modules have contacts that accept LEDs ... makes a big difference", and that pi0.5 needs real fine-tuning because SO-101 is not in its pretraining data (`KF4w0J4vhzg` comments).
- Viewer tip: "put sticky grip tape on the fingers, collect data with a variety of floor **textures** ... try the multitask DiT model" (`KF4w0J4vhzg` comments).
- Viewer tip, to which the creator said "didn't know I absolutely needed it": a **foot pedal** for episode control during recording (`-7qtNagZCpY` comments).
- Creator, on "is SO-101 strong enough?": "for picking lightweight stuff it's enough" (`U67Lpjivayw` comments).

### Interp (for us)
- Our setup already removes his biggest latency problem: on the DGX Spark everything is local over USB, with no Pi→PC hop. **Still measure** the observation-acquisition time with 3 cameras. Three USB cameras on one controller can hit bandwidth limits and force lower FPS or MJPEG. His fix was a lower resolution to get the FPS.
- Add a **desired-vs-actual joint position plot** to evaluation runs. It is a cheap way to find power or torque limits (especially the shoulder and the 7.4 V servos at full reach) and to avoid blaming the policy.
- Use a proper power supply and cable with enough current for the follower.
- Consider TPU or grip-taped fingers. They are gentler on the gripper servo and stop overload-LED trips during long recording sessions.
- Freeze the gripper and container look **before** recording the main dataset. A visual change cost him about 4 points (96 → 92%).

---

## 2. Data collection practice

### Stated: chronology with numbers
1. **ACT v1 (desk):** **50 episodes, about 2 h** of gamepad teleop. Each started with a **preset** start pose, then manual grasp, then a preset to bring the sock back and drop it (`KF4w0J4vhzg` 01:40–01:55).
   - Failure: **"ghost sock"**. With the sock removed, the arm still reached forward, because "every demo started with an arm moving forward. So the model copied the pattern" (`KF4w0J4vhzg` 02:38–03:00; short `TCunnpNjGc4`). **His wife spotted it.**
   - Fix: **+10 episodes** with **manual (varied) starts** and **no-sock negatives** where the arm scans left/right and does nothing. Fixed (`KF4w0J4vhzg` 03:05–03:22; `TCunnpNjGc4` 00:38).
2. **Background sensitivity:** 2 weeks later the arm froze halfway. The cause was a **curtain of similar colour to the sock** that was not in the training background. Removing the curtain fixed it. A visually different sock also failed. "If the dataset is narrow, the robot becomes narrow too" (`KF4w0J4vhzg` 03:58–04:30).
3. **ACT v2 (mobile), "socks battlefield":** varied socks, locations, robot angles, backgrounds, time of day, camera views, obstacles. **About 70 episodes, including about 10 no-sock (scan only) episodes**, plus **correction/recovery samples**: "If the robot failed the first grab, I didn't stop the episode. I moved the arm back, tried again, and continued until it picked up the sock." He called these "one of the most important parts of the dataset" (`KF4w0J4vhzg` 07:52–08:55).
4. **Shadow false positives:** he added **negative shadow examples** (the shadow is visible and the arm does nothing). The robot then ignored the shadow about **85%** of the time (`KF4w0J4vhzg` 09:40–10:10).
5. **More edge cases:** imperfect sock positions (too far, too close), more do-nothing examples, more shadows. Success went from **38/50 to 45/50** (`KF4w0J4vhzg` 11:30–11:45). The final ACT dataset was about **80 episodes** (`U67Lpjivayw` 00:20, 03:19).
6. **Pi0.5:** the same 80 sock episodes, now with a fixed task string (`U67Lpjivayw` 03:00–03:30). For a second task he added **50 garbage episodes** in his office: scan, pick only the crumpled paper, ignore socks, gloves and tennis balls, **hold the item if the trash can isn't visible**, drop only when it is (`U67Lpjivayw` 08:47–09:15). **Imbalance 80:50 (about 60:40)** caused one-way task leakage (sections 3 and 5).
7. **Part 5 balanced dataset: 100 episodes per task (200 in total)** with the leader arm, **2 days** to collect (`-7qtNagZCpY` 02:48, ~04:45):
   - **Half daylight, half night**. Episode types were **mixed inside each session**. **One fixed instruction per task.**
   - **Six episode types**, each aimed at an earlier failure (`-7qtNagZCpY` 04:18–04:40):
     1. single target;
     2. target next to the other task's object;
     3. only a wrong object (e.g. sunscreen bottle), arm stays home;
     4. **retract**: the episode starts with the arm reached out, and it comes back;
     5. **remove**: the target is taken away mid-reach;
     6. empty floor: look around, stay home.
   - **He practised the awkward motion (the sock drop over the robot's back) before recording** to get smooth trajectories: "I trained myself before training the robot" (`-7qtNagZCpY` 03:40–03:50).
8. **Dataset deep dive (finding the root cause in the data):** after adding the YOLO box, the robot still reached for the sock when asked for garbage, 73% of the time. He went through the **rollout logs line by line**. Some reaches followed false YOLO boxes (confidence 30–40% vs. a threshold of 25%). Others had **no box at all**, so the problem was the policy and therefore the data: "Only seven episodes per task had the other task's object in front with no box. That's about 2% of the frames", against **70** garbage episodes with garbage + box + reach (`-7qtNagZCpY` 10:40–11:20).
9. **Round 2:** **+20 episodes per task** of "no movement, other task's object only", **+10 DAgger correction episodes per task**, giving a **total of 260 episodes** (`-7qtNagZCpY` 12:05–12:50).
10. **Final data volume:** "That's about only **1 hour of data** trained with only 10,000 steps" (`-7qtNagZCpY` 15:24).

### Stated: subtle data artifacts
- **Teleop habits get learned.** He always paused about **0.5 s** with the gripper open before closing it. The policy learned the pause, and with small chunk sizes it **got stuck** in the open-gripper state (non-Markovian behaviour) (`KF4w0J4vhzg` 12:15–12:40).
- **Every garbage episode had the basket/trash can in view**, so with the basket removed the robot picks the garbage up and then moves back and forth with nowhere to put it (`-7qtNagZCpY` 15:40–15:58).
- **The object leaves the wrist-cam frame when the arm over-reaches.** The arm freezes instead of retracting. His proposed fix is to record recovery examples of that situation (`U67Lpjivayw` 15:41–16:00).

### Interp (for us)
- Since we are a static desk arm, our main risk is the **"same background, same start pose"** trap. Vary the start pose (no fixed preset), background clutter, lighting (day/night, lamp on/off), object type/colour and table texture **within** sessions. Do not add each variation in its own block.
- From day one, budget **about 10–20%** negative/do-nothing episodes (empty scene, distractor only), **retract** and **remove** episodes, and **recovery-after-failed-grasp** continuations.
- Make the leader-arm motion deliberate and pause-free. Practise first, and avoid stopping before a gripper close unless you want that pause reproduced.
- **Keep counts balanced per task and per scenario type.** Count frames as well as episodes: 7 episodes are about 2% of frames, which is effectively invisible to the policy.
- Any object that is always in view (container, fixture) becomes a cue the policy depends on. Either always keep it in place at deployment, or vary or remove it in some demos.

---

## 3. Models tried, hyperparameters and results

### ACT [Stated]
- Default LeRobot ACT, about **50M params**, **chunk size 100**, **batch size 8**, trained on the RTX 5070 Ti.
- **Training steps:** two different statements. Part 3 says "around **3.5 hours** with **10,000** training steps and batch size of eight" (`KF4w0J4vhzg` 02:00–02:06). Part 4 says "ACT with **100,000** steps, 50 million parameters, batch size of eight, training time was **3 hours**" (`U67Lpjivayw` 03:40).
- Results:

| Run | Result |
|---|---|
| v1 (50 eps, desk) | worked when a sock was present, ghost-sock reaches otherwise |
| v2 (≈70 eps, mobile, diverse + corrections) | **38/50 (76%)**, also worked in a new room outside the bedroom (`KF4w0J4vhzg` 09:16–09:30) |
| v3 (≈80 eps, + edge cases and shadows) | **45/50 (90%)** (`KF4w0J4vhzg` 11:41) |

- **Chunk size ablation** (100 default vs. 10 vs. 1): smaller chunks gave more jitter and shake, and the arm got stuck at the open-gripper pause (`KF4w0J4vhzg` 11:55–12:40).
- A remaining ACT failure mode: anything vaguely sock-like was a sock (gloves, underwear, feet) (`KF4w0J4vhzg` 10:38–10:48).
- In a comment, the creator suggested **ACT model size could be reduced** for such a simple task to run on-device. Candidate parameters: `dim_model`, `dim_feedforward`, `n_vae_encoder_layers` (`KF4w0J4vhzg` comments).

**[Interp]** 3–3.5 h is consistent with LeRobot's default ACT `steps=100_000` at batch 8. 10k steps in 3.5 h would be unusually slow. I would treat **100k steps / batch 8** as the real setting.

### pi0.5, action-expert-only fine-tune [Stated]
- LeRobot pi0.5 (PaliGemma VLM + flow-matching action expert). Post-training was **action expert only, VLM backbone frozen**. About **700M trainable params**, **20,000 steps, batch size 16** (`U67Lpjivayw` 03:32–03:52).
- **7 days → 10 hours:** "the gradient checkpointing was forcing a second completely unnecessary pass through the frozen backbone layers for backprop ... After properly freezing those parameters, training time dropped from 7 days to 10 hours, 17× better" (`U67Lpjivayw` 04:05–04:38). In a comment: "20k training steps, batch size 16, action expert only (~700M), took around **9 hours**" on the 5070 Ti (`KF4w0J4vhzg` comments).
- **Training loss was very spiky** compared with ACT. He ignored this and evaluated on the robot (`U67Lpjivayw` 04:39–04:50).
- **The multi-task model's loss stayed consistently higher** than the sock-only model's (`U67Lpjivayw` ~11:00).

| Experiment (pi0.5, expert-only) | Result |
|---|---|
| Sock only, 80 eps, bedroom, correct instruction | **48/50 = 96%** (ACT was about 90%) (`U67Lpjivayw` 05:01) |
| Same, nonsense instruction "a pink elephant flying" | **45/50** (`U67Lpjivayw` 05:28–05:45) |
| Same, **no instruction** | "nearly identical" (`U67Lpjivayw` 06:09) |
| Distractor objects | grabbed them **10/10** under both the real and the nonsense instruction (`U67Lpjivayw` 06:49) |
| Two-task (sock 80 + garbage 50), **retrained from the base pi0.5 checkpoint on both datasets together** (to avoid catastrophic forgetting), **30k steps, about 12 h** | Sock: **87% office / 93% bedroom**. Garbage: **43% office / 50% bedroom** (30 trials each) (`U67Lpjivayw` 09:17–10:50) |
| Two-task failure breakdown | about **1 in 5 failed garbage attempts** was the right object with the wrong task motion (sock drop to the back). The leak was **one-way only** (garbage → sock never, 0/60). Grasp failure was **40% office / 27% bedroom** for garbage vs. **13% / 7%** for socks (`U67Lpjivayw` 11:17–12:25) |
| Language test: sock and garbage both present, 30 trials per instruction | "pick up the sock": **100%** correct. "pick up the garbage": **70%** did the garbage task (a few grabbed the sock but did the garbage motion), **30%** did the full sock action (`U67Lpjivayw` 13:55–14:40). Part 5 recap: of that 30%, **18%** were with the garbage and **12%** with the sock (`-7qtNagZCpY` 00:40–00:58) |
| Part 5: balanced 100+100 eps, expert-only, 20k steps | task leakage **gone**. **96%** success with one object + correct instruction (sometimes needing several grasp tries). Retract and empty-floor cases: **0 failures in 30 trials per task**. Distractors (tennis ball, sunscreen, battery, screwdriver, other task's object): ignored **only the tennis ball** (`-7qtNagZCpY` 04:58–05:45) |
| + YOLO box baked in, expert-only, 20k steps | leaves random distractors alone. Asked for garbage with only a sock present: still went for the sock **73%** in 30 trials. Dual-object precision poor (`-7qtNagZCpY` 09:45–10:20) |
| + round 2 (threshold 50%, 12 px box, +20 no-move eps/task, +10 DAgger eps/task = 260 eps) | other-task-object-alone: **73% → 0%** wrong reaches. Both objects present: right one **about 50%**, precision "still sucks" (`-7qtNagZCpY` 12:47–13:05) |

### pi0.5 with LoRA [Stated]
- Rationale: with expert-only training the VLM is frozen, so "the policy can barely learn to connect the word garbage or sock with the target in the image". Full fine-tuning of 3.3B params is not feasible at home (`-7qtNagZCpY` 13:15–13:40).
- **LoRA rank 32 on both the language model and the action expert** (`-7qtNagZCpY` 13:46). In a comment he gave the training flags: "I trained the language model + action expert `--steps=10000 --batch_size=16 --policy.optimizer_lr=2.5e-4 --policy.scheduler_decay_lr=2.5e-5`". He used the **default chunk of 50** and advised tuning `queue_threshold` / `execution_horizon` (`-7qtNagZCpY` comments). LoRA alpha was not stated by him. The commenter used alpha 32 with the vision encoder frozen, and the creator did not contradict this.
- **LoRA on the original 200 episodes, no YOLO, 10k steps:** left distractors alone, **picked the right object 93%** of the time, and the **precision problem was solved** (could grasp the tiniest crumpled paper) (`-7qtNagZCpY` 13:52–14:20).
- **LoRA on 260 episodes with YOLO boxes, 10k steps:** "fixed every case on the list". That covers one-object distractors, other-task object alone, and both together, for both tasks: "50 trials, near perfect score" (`-7qtNagZCpY` 14:29–14:50). In a **new room** (living room) "the performance didn't drop significantly". Some first grasps were imprecise but it recovered (`-7qtNagZCpY` 15:10–15:25).
- LoRA training time was not stated.

### Interp (for us)
- **Highest-value result:** for pi0.5, **LoRA on the language model + action expert (r=32, 10k steps, bs16, lr 2.5e-4 → 2.5e-5)** beat 20k-step expert-only training on object selection *and* grasp precision. Expert-only training made the language input nearly decorative (the pink-elephant and no-instruction tests).
- Before training pi0.5 in LeRobot 0.7, check that frozen modules really have `requires_grad=False` and that gradient checkpointing doesn't recompute frozen backbone layers. Check the step time against roughly 1.6–1.8 s/step (his about 9–10 h / 20k steps at bs16 on a 5070 Ti). If you see something near 30 s/step, you have his bug. Also verify which PEFT/LoRA options LeRobot 0.7 exposes for pi05. He may have used his own patch, so check his repo.
- The DGX Spark's 128 GB unified memory removes his memory constraints (gradient checkpointing may be unnecessary). Its memory bandwidth (~273 GB/s) is much lower than a 5070 Ti's, though, so **per-step time may not be faster**. Benchmark a few hundred steps first.
- **Save checkpoints often:** a Windows update killed his overnight run before the first checkpoint (`U67Lpjivayw` 09:50–10:12). Use a small `--save_freq`.
- ACT is the right first baseline: about 3 h to train, 90% with about 80 good episodes. pi0.5 bought +6 points single-task, plus language-based multi-task.

---

## 4. Smoothness and motion-quality fixes

### Stated
- **ACT naive chunking** (one inference, execute all 100 actions, then observe again) "already works pretty well" (`KF4w0J4vhzg` 04:38–04:55).
- **ACT temporal ensembling** (infer at every step and take a weighted average of the overlapping predictions) needs the full loop inside **33 ms at 30 Hz**. Over TCP: 65 ms observation + 20 ms inference meant the loop dropped to **12 Hz**, and the arm was **worse than naive chunking**. Over direct USB: 1.2 ms + 20 ms fit in the budget, and the result was **visibly smoother, less jumpy, constantly self-correcting** (`KF4w0J4vhzg` 04:57–06:50).
- **Chunk size:** 100 good, 10 or 1 jittery and stuck (see section 3).
- **pi0.5 synchronous rollout:** pauses between chunks while waiting for inference. The effective rate was about **13 Hz** vs. the 30 Hz target (`U67Lpjivayw` 07:19–08:15).
- **Real-time chunking (RTC):** infers the next chunk while the current one runs and inpaints the transition with flow matching. It raised the rate to **about 20 Hz** and removed most visible pauses. Costs: compute or latency, possible jitter and accuracy loss, and **repeated back-and-forth motions** "caused by conflicting fresh observations and frozen past" (`U67Lpjivayw` 07:45–08:35).
- **Part 5 "side quest"** (`-7qtNagZCpY` 06:05–08:05):
  1. **Disable Nagle's algorithm**: **20 → 29 Hz** (target 30).
  2. RTC with pi0.5's **50-action chunk**. Tune the **queue threshold** (how often a new inference runs) and the **execution horizon** (how many steps are blended). He referenced a Dream Machines blog visualising them. "By default, the back-and-forth hesitation is the result of planning new motions too frequently." He tried many combinations and settled on one with less re-planning. **The exact values were not given.**
  3. **Exponential moving average low-pass filter on commands** ("action smoothing alpha"): alpha = 1 means no filtering. **alpha 0.5 → jitter down to 38%** (of the unfiltered level). **alpha 0.3 → 21%**, but with more delay and lower precision. **"alpha 0.5 is the sweet spot."**
- From a comment reply: executing **only 10 actions per chunk is too low**, because the policy re-plans too often and jitters, which hurts precision. Use the default 50 (`-7qtNagZCpY` comments).

### Interp (for us)
- On the Spark everything is local, so ACT temporal ensembling (`temporal_ensemble_coeff`, which requires `n_action_steps=1`) should fit in a 33 ms budget **if** 3-camera capture plus ACT inference stays below about 30 ms. Measure it.
- For pi0.5, RTC or async inference with **less frequent re-planning** plus an **EMA filter of about 0.5** on joint targets is a proven recipe. Apply the EMA to the gripper carefully, because a lag on close can cost grasps.
- An EMA filter is not standard LeRobot as far as I know. It is likely in his repo's robot-client code. It is easy to add as a post-processing step.

---

## 5. Evaluation methodology

### Stated
- **Trial counts:** 50 trials for headline numbers (ACT 38/50, 45/50; pi0.5 48/50, 45/50; final LoRA "50 trials, near perfect"), **30 trials per condition** for multi-task, room and language tests, and **10** for distractor probes. He called them "few trials per test, not a benchmark, but the pattern showed up fast" (`-7qtNagZCpY` ~05:45).
- **Success** = correct object picked **and** dropped in the correct container (back basket for socks, front trash can for garbage) with the task-appropriate motion. "Right task, wrong object" counted loosely as partial.
- **Ablation probes he used:**
  - instruction swap (nonsense string)
  - no instruction
  - distractor objects
  - other task's object alone
  - both objects together with each instruction
  - unseen room (bedroom vs. office vs. living room)
  - target removed mid-reach
  - arm starting extended (retract)
  - empty floor
  - basket removed
  - re-running an old model after hardware or visual changes as a regression check (96 → 92%)
- **Failure taxonomy he used:**
  - ghost reach (no object)
  - background confusion (curtain)
  - shadow grasp
  - out-of-range target (too far or too close, no attempt)
  - wrist-cam occlusion by the gripper
  - wrong object (sock-like items)
  - **right object, wrong task motion** (task leakage, and which direction)
  - grasp failure (separated from selection errors, per room)
  - reaching into empty space instead of scanning
  - freezing when the object leaves the wrist view
  - **very slow** episodes ("minutes to finish a task that should take seconds")
  - knocking over the trash can
  - hardware tracking gap (desired vs. actual shoulder position)
  - confusion when the container is absent
- **Debugging via logs:** per-step rollout logs of YOLO detections and confidences, used to separate perception errors from policy errors (`-7qtNagZCpY` 10:40–11:10).
- A viewer suggested Fisher's exact test for the 100% vs. 70% language result; it is significant (`U67Lpjivayw` comments).

### Interp (for us)
- Adopt a fixed eval sheet: about 20–50 trials per condition, with a split between **selection error / grasp error / place error / timeout**.
- Always include a **no-object trial** and a **distractor-only trial**.
- Log the per-step policy inputs and outputs (and any detector outputs) so failures can be traced to data rather than guessed.

---

## 6. Tricks

### YOLO target box [Stated] (`-7qtNagZCpY` 08:15–09:50, 12:00–12:10)
- **Labelling:** sampled **1 frame every 180** from the whole dataset. Draft boxes came from **Grounding DINO** text prompts (one prompt per class: "a sock", "a crumpled paper"), and he hand-corrected the bad ones. He labelled only the first half manually, then let the trained YOLO pre-label the second half and adjusted it.
- **Data:** **400+ training images, 100 validation**.
- **Model:** **YOLO11n from COCO weights**, **mAP@50 = 0.84** (garbage higher than sock).
- **How it is fed to the policy:** a **processor step reads the instruction** ("pick up the garbage") and maps it to the target class. **Every detection of that class gets a green box drawn into the base-camera image only**. The **wrist camera never gets a box**, because boxes there would be noisy. With no target in view the image is left unchanged.
- **Training consistency:** he ran YOLO over **every frame of all training episodes and baked the boxes into the videos**, then retrained, "so the model sees the same kind of image in training and in rollouts".
- **Round 2 tuning:** confidence threshold **25% → 50%** (false boxes at 30–40% had triggered reaches). Box border **6 px → 12 px**, to make it a more prominent cue.
- **Effect:** with expert-only training the box helped with random distractors, but the policy did **not** strictly follow it. Only after LoRA did the box + data combination give near-perfect selection. Without boxes, LoRA alone already reached 93% right-object.

### DAgger [Stated] (`-7qtNagZCpY` 12:15–12:45)
- The policy runs autonomously. When it starts to misbehave, he **takes over with the leader arm** and corrects it, either back home or over to the right object. **Each correction is saved as a new episode.** He did **10 per task**.
- **[Interp]** This needs a leader arm that can be brought into sync with the follower's current pose before takeover. Practically: pause the policy, move the leader to match, then record. Check whether LeRobot 0.7 supports an intervention or takeover mode, or whether his repo has one.

### Language conditioning [Stated]
- Single task + a fixed instruction means the **language is ignored** (shortcut learning: "vision alone was enough to predict action") (`U67Lpjivayw` 06:20–06:35).
- Two tasks with distinct instructions: **language does matter** (100% vs. 70%), but errors flow toward the majority-data task (`U67Lpjivayw` 14:45–15:10).
- Balanced data fixed which **motion** was used. Grounding the **object** to the word needed **LoRA on the language model** (`-7qtNagZCpY` 05:45, 13:15–14:20).

### Other
- In a comment, the creator mentioned YOLO26's monocular depth estimation and LiDAR as possible fixes for shadows (`KF4w0J4vhzg` comments).
- He linked Mobile ALOHA (arXiv 2401.02117) for base-plus-arm learning (not relevant to us).

### Interp (for us)
- For a multi-object desk task, an overlay is a cheap extra signal: draw the target box on **one** fixed external camera (one of our 3), and keep the wrist cam clean. It must be applied identically to training data (re-encoded videos) and at inference.
- For single-task use, keep one fixed instruction. Don't expect language to do anything.

---

## 7. Open problems they still had [Stated]
- **Container absent** → the robot picks the garbage up, then oscillates. All garbage demos had the basket in view (`-7qtNagZCpY` 15:40).
- **No navigation:** the base is driven by hand, and only the arm is learned. Nav is "not yet added" (comments).
- **Occasional very slow episodes** (minutes) across all models (`U67Lpjivayw` 15:20).
- **Object leaves the wrist view → freeze**, with no retract behaviour (`U67Lpjivayw` 15:41).
- **Knocks the trash can over** (`U67Lpjivayw` 15:36).
- **RTC tuning trade-off:** precision vs. reactivity vs. hesitation. The final parameter values were not published in the video.
- **Spiky pi0.5 loss.** He did not investigate.
- **First-grasp precision** in new rooms is imperfect (recovers via retry).
- **Shadows** were only about 85% solved with ACT. Not re-measured with pi0.5.
- **Untested:** high-precision tasks. "I never tested or needed to have very high precision" (comments).
- **Not measured:** the effect of the frozen backbone vs. LoRA on training time.

---

## 8. Consolidated checklist for our setup [Interp]
1. **Teleop with the leader arm only.** No presets, varied start poses, and practise motions before recording. No habitual pauses.
2. **Plan scenario types before recording:**
   - nominal
   - target + distractor
   - distractor only (stay home)
   - empty (stay home / scan)
   - start-extended retract
   - target removed mid-reach
   - recovery after a failed grasp
   Balance them, and mix types within each session.
3. **Vary lighting** (day/night and lamp), background, table texture and object instances. Watch for shadows and similar-coloured background items.
4. **Fix the hardware and visual appearance** (gripper fingers, fixtures) before the main dataset.
5. **Baselines:** ACT (chunk 100, bs 8, about 100k steps). Try temporal ensembling if the local loop fits in 33 ms.
6. **pi0.5:** verify freezing and gradient-checkpointing behaviour. Expert-only at 20k steps is quick. **LoRA r=32 on LM + expert at 10k steps, bs16, lr 2.5e-4 → 2.5e-5** is the better recipe for object or language grounding.
7. **Inference:** pi0.5 chunk 50 with RTC/async, less frequent re-planning, EMA alpha about 0.5. If any network hop exists, set TCP_NODELAY.
8. **Evaluation:** 30–50 trials per condition, a failure taxonomy, and desired-vs-actual joint plots and per-step logs.
9. **Add DAgger rounds** (about 10 corrections per task) once the base policy works.
10. **Checkpoint frequently.**
