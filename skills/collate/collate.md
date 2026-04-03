---
name: sr:collate
description: Merge R1+R2 markdown extractions into narrative Excel
triggers:
  - "collate data"
  - "merge extractions"
  - "sr:collate"
---

# Scoping Review — Collate Extractions

Read `scoping-review.yaml`. Parse all R1 and R2 markdown files, merge, and output a narrative Excel workbook.

## Process

Run: `python3 {skill_dir}/scripts/collate_narratives.py`

The script:
1. Reads all `reviewer1/*.md` and `reviewer2/*.md` files
2. Parses `**Label:** Value` patterns from raw markdown
3. Maps labels to standardised columns using regex field matching
4. Merges R1 (primary) + R2 (fallback) for each study
5. Outputs `{output_dir}/narrative_extraction.xlsx`

## Output

- Excel workbook with one row per study, all extracted fields as columns
- Field Coverage sheet showing % non-empty per field
- Summary sheet with study counts
