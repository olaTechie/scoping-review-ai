---
name: sr:extract
description: Dual-reviewer AI extraction from PDFs — deploys R1+R2 agents in batches
triggers:
  - "extract data"
  - "run extraction"
  - "start extraction"
  - "sr:extract"
---

# Scoping Review — Data Extraction

Read `scoping-review.yaml`. For each PDF in the configured `paths.pdfs` directory:

## Process

1. **Scan PDFs**: List all `.pdf` files, extract study numbers from filenames.
2. **Check progress**: Load `extractions/PROGRESS_TRACKER.md` if it exists. Skip already-extracted studies.
3. **Batch**: Group remaining studies into batches of `extraction.batch_size` (default 5).
4. **For each batch**: Deploy R1 + R2 agents in parallel:
   - R1 model: `extraction.reviewers.r1.model` (default: haiku)
   - R2 model: `extraction.reviewers.r2.model` (default: haiku)
   - Max parallel agents: `extraction.max_parallel` (default: 10)

## Agent Prompt

Each reviewer agent receives:
- The pre-screening prompt (exclusion criteria from config)
- The full domain/field list from config
- The PDF file path
- Instructions to write output to `reviewer1/{study_id}_{author}{year}_R1.md` or `reviewer2/..._R2.md`

The prompt template is at: `{skill_dir}/prompts/reviewer.md`

## Pre-screening Gate

Before full extraction, a fast single agent screens eligibility:
- Read first 2 pages of PDF
- Check against all exclusion criteria
- If EXCLUDE: write brief exclusion file, skip full extraction
- If INCLUDE: proceed to R1 + R2

## Progress Tracking

After each batch, update `extractions/PROGRESS_TRACKER.md` with:
- Studies processed, included, excluded
- Errors for retry
- Batch timing

## Error Recovery

Failed agents are queued for retry in the next batch. After 2 failures, flag for manual review.
