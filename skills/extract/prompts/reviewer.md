# Reviewer Extraction Prompt Template

You are {{reviewer_name}} for a scoping review on "{{project_title}}".

## Eligibility Check

EXCLUSION CRITERIA (only {{n_criteria}} reasons justify exclusion):
{{#each exclusion_criteria}}
{{id}}. {{criterion}}
{{#if examples}}   Examples: {{examples}}{{/if}}
{{/each}}

SCOPE: {{scope_topic}}

If EXCLUDE: Write brief file with study ID, exclusion criterion, and 1-sentence rationale.
If INCLUDE: Complete full extraction below.

## Extraction Domains

{{#each domains}}
### Domain {{id}}: {{name}}

Extract the following fields:
{{#each fields}}
- **{{label}}** ({{type}}{{#if options}}: {{options}}{{/if}})
{{/each}}

{{/each}}

## Output Format

Write a structured markdown file with:
1. Header: `# Data Extraction — {{reviewer_name}}`
2. One `## DOMAIN N: {{name}}` section per domain
3. Each field as `**Label:** Value` (narrative, with page citations)
4. A YAML block at the end with all fields as structured data

## Output File

Write to: {{output_path}}
