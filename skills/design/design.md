---
name: sr:design
description: Generate a professional Word extraction form and pre-screening prompt from config
triggers:
  - "design extraction form"
  - "create form"
  - "sr:design"
---

# Scoping Review — Design Extraction Form

Read `scoping-review.yaml` from the project directory. Generate two outputs:

1. **Extraction form** (`.docx`) — a professionally formatted Word document with:
   - Title page (project title, authors, framework)
   - Instructions & conventions (NR, NA, recording rules)
   - Scope & eligibility criteria (from config)
   - One table per extraction domain (from config domains/fields)
   - Maturity scale reference (if applicable)

2. **Pre-screening prompt** (`.md`) — the eligibility screening prompt used by `sr:extract`:
   - Lists all exclusion criteria from config
   - Provides explicit "do not exclude" examples
   - Format: markdown file saved to `{output_dir}/pre-screening-prompt.md`

## Implementation

Run the Python script: `{skill_dir}/scripts/create_extraction_form.py`

The script reads config via `lib/config.py` and generates the Word document using `python-docx`.
