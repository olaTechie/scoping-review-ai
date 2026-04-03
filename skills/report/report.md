---
name: sr:report
description: Generate a professionally formatted Word summary report
triggers:
  - "generate report"
  - "summary report"
  - "word report"
  - "sr:report"
---

# Scoping Review — Summary Report

Read `scoping-review.yaml` and `{output_dir}/coded_clean.json`. Generate a Word summary report.

## Process

Run: `python3 {skill_dir}/scripts/create_summary_report.py`

The script:
1. Reads clean JSON + config
2. Computes summary statistics per field
3. Generates Word document with:
   - Title page (from config: title, authors, year)
   - Executive summary with stat boxes
   - Section per domain with tables
   - Key findings and conclusions
   - Deliverables list

## Output

`{output_dir}/summary_report.docx`
