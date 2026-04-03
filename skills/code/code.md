---
name: sr:code
description: Convert narrative extractions to typed JSON using Haiku coding agents
triggers:
  - "code data"
  - "json coding"
  - "code to json"
  - "sr:code"
---

# Scoping Review — JSON Coding

Read `scoping-review.yaml`. Convert narrative markdown extractions into typed JSON.

## Process

1. Run `python3 {skill_dir}/scripts/prepare_batches.py` — reads R1+R2 files, serialises into batches
2. Deploy Haiku agents (one per batch) with the coding prompt
3. Each agent reads its batch and outputs a JSON array
4. Merge all batch JSONs into `{output_dir}/coded.json`
5. Validate types and deduplicate

## JSON Schema

Auto-generated from config `extraction.domains` + `coding.json_schema`:
- `coding.typed_fields.numbers` → numeric fields (0-1 decimals for metrics)
- `coding.typed_fields.booleans` → boolean fields
- `coding.typed_fields.arrays` → array fields
- `coding.typed_fields.enums` → enum fields with allowed values

## Batch Configuration

- `coding.batch_char_budget` (default: 250000) — max chars per batch
- Field values truncated to 200 chars for token efficiency
