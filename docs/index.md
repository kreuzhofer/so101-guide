# SO-101 Field Guide

From a box of servos to a follower arm that mirrors your hand, and then to a policy that sorts objects on its own, all driven from an NVIDIA DGX Spark. Part 1 builds the arms and involves no AI. Part 2 records demonstrations and trains policies.

<div class="arms" markdown>
<figure markdown>
![SO-101 leader arm with handle and trigger](assets/SO101_Leader.webp)
<figcaption><strong>Leader</strong> · the arm you move by hand. Light gearing, handle and trigger.</figcaption>
</figure>
<figure markdown>
![SO-101 follower arm with gripper](assets/SO101_Follower.webp)
<figcaption><strong>Follower</strong> · the arm that copies it. Six identical servos and a gripper.</figcaption>
</figure>
</div>

## What you will have at the end

- Two assembled SO-101 arms, each with six servos numbered 1 to 6.
- A DGX Spark with LeRobot installed, verified and talking to both arms.
- Both arms calibrated, with the calibration backed up.
- A one-line command that starts the follow-me demo: you move the leader, the follower copies it.
- A training workcell with an upgraded gripper, a printed task kit and three cameras.
- A recorded dataset, a trained policy, a fixed test that measures it, and a loop to improve it.

## Part 1: build the arms

Do the chapters in order. The servo IDs in chapter 4 are much easier to set **before** the servos are screwed into the arms, which is why assembly comes after it.

<ol class="route">
<li><div><a href="01-parts.html">Parts and tools</a><span>Sort the twelve servos, check boards and power supplies.</span></div></li>
<li><div><a href="02-spark-setup.html">Prepare the Spark</a><span>Install LeRobot, verify the GPU and the command-line tools.</span></div></li>
<li><div><a href="03-ports.html">Controller boards and ports</a><span>Give each arm a fixed device name.</span></div></li>
<li><div><a href="04-servo-ids.html">Servo IDs</a><span>Write IDs 1 to 6 into each servo, one at a time.</span></div></li>
<li><div><a href="05-assembly.html">Assemble the arms</a><span>Build both arms joint by joint and daisy-chain the servos.</span></div></li>
<li><div><a href="06-calibration.html">Calibrate</a><span>Teach both arms the same zero point and joint ranges.</span></div></li>
<li><div><a href="07-follow-me.html">Follow-me demo</a><span>Run teleoperation and wrap it in a demo script.</span></div></li>
<li><div><a href="08-cameras.html">Cameras</a><span>Add three cameras with stable names and test them under load.</span></div></li>
<li><div><a href="09-troubleshooting.html">Troubleshooting</a><span>Ports, servos, calibration, cameras.</span></div></li>
</ol>

## Part 2: record and train

<ol class="route" start="10">
<li><div><a href="10-gripper.html">Gripper upgrades</a><span>Compare the free grip upgrades and fit one before recording.</span></div></li>
<li><div><a href="11-task-kit.html">Task kit and workcell</a><span>Print four objects and two buckets, fix the scene, light and cameras.</span></div></li>
<li><div><a href="12-recording.html">Record demonstrations</a><span>Plan the episodes, record with the leader arm, clean and merge.</span></div></li>
<li><div><a href="13-training.html">Train a policy</a><span>Train ACT on the Spark, a desktop GPU or the cluster.</span></div></li>
<li><div><a href="14-evaluation.html">Run and evaluate</a><span>Run the policy, score it with a fixed test, smooth its motion.</span></div></li>
<li><div><a href="15-improving.html">Improve the policy</a><span>Turn failures into targeted data and corrections; move to stage 2.</span></div></li>
<li><div><a href="16-roadmap.html">Roadmap</a><span>VLAs, simulation and video generation, in the order worth trying.</span></div></li>
</ol>

## How the pieces connect

<div class="diagram">
<svg viewBox="0 0 640 250" role="img" aria-label="The DGX Spark connects by USB to two controller boards. Each board has its own power supply and drives a chain of six servos.">
  <rect class="box-accent" x="20" y="85" width="130" height="80" rx="8"/>
  <text x="85" y="120" text-anchor="middle" font-weight="600">DGX Spark</text>
  <text class="small" x="85" y="140" text-anchor="middle">LeRobot 0.7</text>

  <path class="wire" d="M150 110 H200 V55 H240"/>
  <path class="wire" d="M150 140 H200 V195 H240"/>
  <text class="mono" x="158" y="48">USB-C</text>
  <text class="mono" x="158" y="212">USB-C</text>

  <rect class="box" x="240" y="25" width="120" height="60" rx="8"/>
  <text x="300" y="51" text-anchor="middle" font-weight="600">Leader board</text>
  <text class="mono" x="300" y="69" text-anchor="middle">/dev/so101_leader</text>
  <rect class="box" x="240" y="165" width="120" height="60" rx="8"/>
  <text x="300" y="191" text-anchor="middle" font-weight="600">Follower board</text>
  <text class="mono" x="300" y="209" text-anchor="middle">/dev/so101_follower</text>

  <path class="wire" d="M300 85 V112"/>
  <text class="small" x="308" y="106">power supply</text>
  <path class="wire" d="M300 165 V138"/>
  <text class="small" x="308" y="152">power supply</text>

  <path class="wire" d="M360 55 H610"/>
  <path class="wire" d="M360 195 H610"/>
  <g>
    <circle class="dot" cx="400" cy="55" r="11"/><circle class="dot" cx="442" cy="55" r="11"/><circle class="dot" cx="484" cy="55" r="11"/><circle class="dot" cx="526" cy="55" r="11"/><circle class="dot" cx="568" cy="55" r="11"/><circle class="dot" cx="610" cy="55" r="11"/>
    <circle class="dot" cx="400" cy="195" r="11"/><circle class="dot" cx="442" cy="195" r="11"/><circle class="dot" cx="484" cy="195" r="11"/><circle class="dot" cx="526" cy="195" r="11"/><circle class="dot" cx="568" cy="195" r="11"/><circle class="dot" cx="610" cy="195" r="11"/>
  </g>
  <text class="small" x="400" y="88" text-anchor="middle">ID 1</text>
  <text class="small" x="610" y="88" text-anchor="middle">ID 6</text>
  <text class="small" x="505" y="88" text-anchor="middle">3-pin daisy chain</text>
  <text class="small" x="400" y="228" text-anchor="middle">ID 1</text>
  <text class="small" x="610" y="228" text-anchor="middle">ID 6</text>
  <text class="small" x="505" y="228" text-anchor="middle">base to gripper</text>
</svg>
</div>

Each arm is a serial bus: one controller board, one power supply, six servos chained with 3-pin cables. The Spark reads the six joint angles from the leader and writes them to the follower, about 60 times per second. This needs no GPU and no camera.

## What this guide is based on

| Item | Version or source |
| --- | --- |
| LeRobot | 0.7 (PyPI release, pinned in chapter 2) |
| Hardware design | [TheRobotStudio/SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100), SO-101 revision |
| Official tutorial | [huggingface.co/docs/lerobot/so101](https://huggingface.co/docs/lerobot/so101) |
| Computer | NVIDIA DGX Spark (Linux, ARM64, CUDA) |

!!! warning "What was and was not tested"
    The commands, prompts and defaults in this guide were read from the LeRobot 0.7 source code and checked against a test install on Linux. They were **not** run on a DGX Spark or on real arms. Every chapter ends with a check that tells you whether the step worked on your hardware.

## Decisions already made

- **The Spark drives the robot.** Arms, cameras, recording and running policies all happen on the DGX Spark; no Raspberry Pi in between.
- **Training goes where it fits.** Small policies train on the Spark, medium ones on a desktop GPU, large ones on B300 nodes or the Slurm cluster (chapters 13 and 16).
- **The guide states conclusions.** Experiment logs live in the repository's [`lab/`](https://github.com/kreuzhofer/so101-guide/tree/main/lab) folder; a result moves into a chapter once it is clear what to do differently.
- **Windows is only kept as a tool.** Feetech's firmware updater runs only on Windows; you will rarely need it.
