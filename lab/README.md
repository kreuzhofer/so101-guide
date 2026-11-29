# Lab notebook

This folder holds working material: research notes, experiment logs and measurements. It is **not** part of the published guide. MkDocs only builds `docs/`, so nothing here appears on the site.

The rule for moving things into the guide: a result goes into `docs/` only once it is clear what a reader should do differently because of it. The guide then states the conclusion; the path that led to it stays here.

## Layout

| Path | Content |
| --- | --- |
| `roadmap.md` | The improvement stages, their exit criteria and their current status |
| `research/` | Background research that the training chapters are based on |
| `runs/` | One file per experiment or session, named `YYYY-MM-DD-short-name.md` |
| `runs/_template.md` | Copy this to start a new run log |

## Research notes

| File | Topic |
| --- | --- |
| `research/01-transcripts.md` | Lessons from the @walnut_sensei SO-101 video series (SockBot) |
| `research/02-repo.md` | Code analysis of github.com/WeikeShi0730/lerobot-on-tracks |
| `research/03-hf-hub.md` | His published datasets and model configurations on huggingface.co/vicshi97 |
| `research/04-lerobot-mapping.md` | How each technique maps onto LeRobot 0.7 and the DGX Spark |
| `research/05-cameras-nvidia.md` | Cameras (USB vs RealSense) and the NVIDIA simulation and video-generation stack |

The research notes were written on 2026-11-29 from public sources. They mark claims as verified, secondary or unverified; check the marks before relying on a number.

## Writing a run log

- One file per session or experiment, even a failed one.
- Record what was changed, the exact command, the dataset and checkpoint names, and the evaluation result in the protocol of chapter 14.
- Write down the conclusion in one sentence at the top once it is known.
- When a conclusion changes guidance, update the affected chapter in `docs/` and link the run log from the commit message, not from the chapter.
