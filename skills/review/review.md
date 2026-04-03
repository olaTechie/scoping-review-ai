---
name: sr:review
description: Lead reviewer consensus — compare R1 vs R2, resolve discrepancies
triggers:
  - "lead review"
  - "consensus review"
  - "resolve discrepancies"
  - "sr:review"
---

# Scoping Review — Lead Reviewer Consensus

Read `scoping-review.yaml`. Compare R1 and R2 extractions for each study.

## Process

1. **List studies**: Find all studies with both R1 and R2 files in `reviewer1/` and `reviewer2/`.
2. **Compare eligibility**: Check if R1 and R2 agree on INCLUDE/EXCLUDE.
3. **Flag discrepancies**: For disagreements, deploy Lead Reviewer agent (model: `extraction.reviewers.lead.model`) to adjudicate.
4. **Compare key fields**: For included studies, compare critical fields across R1 and R2. Flag significant differences.
5. **Output**: Write `extractions/consensus_log.md` with all decisions.

## Lead Reviewer Agent

When called to resolve a discrepancy:
- Reads both R1 and R2 files
- Reads the original PDF
- Makes a decision with rationale
- Writes to consensus log

Prompt template at: `{skill_dir}/prompts/lead-reviewer.md`
