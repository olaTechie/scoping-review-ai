---
name: sr:dashboard
description: Build and deploy an interactive showcase dashboard to GitHub Pages
triggers:
  - "build dashboard"
  - "deploy dashboard"
  - "create dashboard"
  - "sr:dashboard"
---

# Scoping Review — Interactive Dashboard

Read `scoping-review.yaml` and `{output_dir}/coded_clean.json`. Build a static Next.js dashboard and deploy to GitHub Pages.

## Process

1. Copy dashboard template from `{skill_dir}/template/` to `{project_dir}/dashboard/`
2. Inject user's clean JSON into `dashboard/public/data/amr_ai_coded.json`
3. Update `dashboard/src/lib/theme.ts` with project title and authors from config
4. Configure pages from `dashboard.pages` in config
5. Run `npm install && npm run build`
6. If `dashboard.repo` is set: create GitHub repo and deploy with `gh-pages`

## Template

The template is a complete Next.js 14 app with:
- Sidebar navigation (configurable pages)
- Scroll-reveal animations (framer-motion)
- Publication-ready charts (recharts)
- Study explorer table (@tanstack/react-table)
- About page with methodology and citation

## Pages (configurable)

Each page in `dashboard.pages` config maps to a route:
- `overview` — Home page with hero, stats, PRISMA flow
- `geographic` — Country map, WHO region, income charts
- `ai-landscape` — AI task, model, data type charts
- `pathogens` — Pathogen, resistance, drug class charts
- `performance` — AUROC scatter, maturity funnel, top studies table
- `trends` — Publication year bars, cumulative area chart
- `explorer` — Searchable/sortable table of all studies
- `about` — Methodology, citation, links
