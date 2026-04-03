---
name: sr:clean
description: Normalise verbose field values to clean categories
triggers:
  - "clean data"
  - "normalise"
  - "transform data"
  - "sr:clean"
---

# Scoping Review — Data Cleaning

Read `scoping-review.yaml`. Normalise all verbose field values in the coded JSON.

## Process

Run: `python3 {skill_dir}/scripts/transform_json.py`

The script:
1. Reads `{output_dir}/coded.json`
2. Applies field-specific normalisers from `lib/normalisers.py`
3. Applies custom rules from `cleaning.normalisation_rules` in config (if any)
4. Filters noise labels from `cleaning.noise_labels`
5. Outputs:
   - `{output_dir}/coded_clean.json`
   - `{output_dir}/coded_clean.csv`
   - `{output_dir}/coded_clean.xlsx`

## Built-in Normalisers

- Country → standard name (+ infer WHO region, income)
- ML model → abbreviation (RF, LR, SVM, etc.)
- Study design → category (Retrospective, Prospective, Computational, etc.)
- Validation → category (Internal, External, Cross-validation, Both)

## Custom Rules

Users can add domain-specific rules in config:
```yaml
cleaning:
  normalisation_rules:
    resistance_type:
      - pattern: "methicillin"
        label: "MRSA"
      - pattern: "carbapenem"
        label: "CRE"
```
