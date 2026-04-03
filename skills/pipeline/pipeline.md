---
name: sr:pipeline
description: Run the full scoping review pipeline end-to-end
triggers:
  - "run pipeline"
  - "full review"
  - "end to end"
  - "sr:pipeline"
---

# Scoping Review — Full Pipeline

Orchestrates all 9 skills in sequence with progress tracking and checkpoints.

## Usage

- Full run: `/sr:pipeline`
- Resume from stage: `/sr:pipeline --from collate`
- Skip a stage: `/sr:pipeline --skip dashboard`
- Dry run: `/sr:pipeline --dry-run`

## Stages

```
[1/9] sr:init ........... Create config (skip if exists)
[2/9] sr:design ......... Generate extraction form
[3/9] sr:extract ........ Dual-reviewer extraction
[4/9] sr:review ......... Lead reviewer consensus
[5/9] sr:collate ........ Merge to narrative Excel
[6/9] sr:code ........... Code narrative -> JSON
[7/9] sr:clean .......... Normalise data
[8/9] sr:report ......... Generate Word report
[9/9] sr:dashboard ...... Build & deploy dashboard
```

## Process

1. Check if `scoping-review.yaml` exists. If not, run `sr:init`.
2. For each stage (respecting `--from` and `--skip`):
   a. Check prerequisites (previous stage output exists)
   b. Run the skill
   c. Log result to `pipeline.log`
3. Print final summary with all outputs and links.

## Checkpoint Resume

If the pipeline is interrupted, re-running it will:
- Detect which stages have completed (by checking output files)
- Resume from the first incomplete stage
- Never re-run a completed stage unless forced with `--force`
