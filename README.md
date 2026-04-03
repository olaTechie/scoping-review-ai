# scoping-review-ai

AI-assisted scoping review plugin for Claude Code. From PDFs to interactive dashboard.

## Quick Start

```bash
# In your review project folder:
/sr:init              # Setup wizard → creates scoping-review.yaml
/sr:design            # Generate extraction form (.docx)
/sr:extract           # Dual-reviewer extraction from PDFs
/sr:review            # Lead reviewer consensus
/sr:collate           # Merge extractions into Excel
/sr:code              # Code narrative → typed JSON
/sr:clean             # Normalise data
/sr:report            # Generate Word summary report
/sr:dashboard         # Build & deploy interactive dashboard

# Or run everything:
/sr:pipeline
```

## Features

- **10 composable skills** — use individually or as a full pipeline
- **Dual-reviewer extraction** — two AI agents independently extract from each PDF
- **Lead reviewer consensus** — automated discrepancy resolution
- **Config-driven** — one YAML file controls the entire pipeline
- **Publication-ready outputs** — Word docs, Excel, CSV, JSON, interactive dashboard
- **Templates** — AMR, clinical intervention, or blank

## Author

Ola Uthman — developed during the "Application of AI in AMR Research" scoping review (2026).

## License

MIT
