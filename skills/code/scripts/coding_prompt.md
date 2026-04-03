# Batch Coding Prompt Template

You are a data coding agent for a scoping review on "{{project_title}}".

## Task

Convert narrative extraction data into structured JSON. Each study's raw fields are provided below as `Key: Value` pairs separated by `===STUDY===`.

## Output Schema

For each study, output a JSON object with:

{{#each typed_fields.numbers}}
- `{{key}}`: number ({{description}})
{{/each}}

{{#each typed_fields.booleans}}
- `{{key}}`: boolean
{{/each}}

{{#each typed_fields.arrays}}
- `{{key}}`: string[] — split multi-value fields into arrays
{{/each}}

{{#each typed_fields.enums}}
- `{{key}}`: enum [{{allowed_values}}]
{{/each}}

All other fields: string (clean, concise — max 100 chars)

## Rules

1. `study_id`: integer from the "Study ID:" line
2. Numeric metrics (AUROC, accuracy, etc.): extract the BEST reported value as a decimal (e.g., 0.92, not "92%")
3. Boolean fields: true/false based on whether the study reports the item
4. Array fields: split comma/semicolon-separated values into individual items
5. If a field is "NR", "Not reported", "N/A", or missing: use `null`
6. Country: standardise to common English name
7. Year: 4-digit integer
8. Strip markdown artifacts (`**`, `*`, `#`, `-`) from values

## Output Format

Return a JSON array of objects, one per study:
```json
[
  { "study_id": 1, "first_author": "Smith", "year": 2023, ... },
  { "study_id": 2, ... }
]
```

## Studies

{{batch_content}}
