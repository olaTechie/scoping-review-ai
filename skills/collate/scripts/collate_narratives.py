#!/usr/bin/env python3
"""
Collate extraction data — parses raw narrative text from R1+R2 markdown files.
Uses filename metadata + citation parsing + regex field matching.

Generalised from the AMR/AI scoping review collate_v2.py.
Reads field definitions and paths from scoping-review.yaml via lib/config.py.
"""

import os
import re
import sys
from pathlib import Path

# Allow imports from lib/
SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_DIR = SCRIPT_DIR.parent.parent.parent
sys.path.insert(0, str(PLUGIN_DIR))

from lib.config import load_config, get_fields, get_path, get_domains
from lib.utils import get_study_number, parse_bold_fields

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("ERROR: openpyxl is required. Install with: pip install openpyxl")
    sys.exit(1)


def build_field_map(config):
    """Build regex field map from config domains/fields.

    For each field, creates regex patterns from the field key and label
    that can match bold-label text in markdown extractions.
    """
    field_map = {}
    for field in get_fields(config):
        key = field["key"]
        label = field["label"]
        # Build patterns: exact key match, label words, common variations
        patterns = [
            rf'^{re.escape(key)}$',
            rf'^{re.escape(label.lower())}',
        ]
        # Add word-boundary patterns for multi-word labels
        words = label.lower().split()
        if len(words) >= 2:
            patterns.append(rf'^{re.escape(words[0])}\s+{re.escape(words[1])}')
        field_map[key] = patterns
    return field_map


def match_field(label, field_map):
    """Match a bold label to a standard column key."""
    lbl = label.lower().strip()
    for col_name, patterns in field_map.items():
        for pat in patterns:
            if re.search(pat, lbl, re.IGNORECASE):
                return col_name
    return None


def parse_filename_meta(fn):
    """Extract author and year from filename like 01_Diane2026_R1.md."""
    m = re.match(r'\d+_([A-Za-z]+\d?)(\d{4})_R[12]\.md', fn)
    if m:
        return m.group(1), m.group(2)
    m2 = re.match(r'\d+_([A-Za-z]+\d?)_(\d{4})_R[12]\.md', fn)
    if m2:
        return m2.group(1), m2.group(2)
    return None, None


def parse_citation_parts(citation_text):
    """Try to extract title, journal, year, first author from a citation string."""
    parts = {}
    ym = re.search(r'\b(19\d{2}|20\d{2})\b', citation_text)
    if ym:
        parts['year'] = ym.group(1)
    jm = re.search(r'\*([^*]+)\*', citation_text)
    if jm:
        parts['journal'] = jm.group(1).strip().rstrip('.')
    am = re.match(r'^([A-Z][a-z]+(?:\s+[A-Z][\w-]*)?)', citation_text)
    if am:
        parts['first_author'] = am.group(1)
    return parts


def extract_study(filepath, field_map):
    """Parse one extraction file, return (mapped_data, status)."""
    try:
        text = filepath.read_text(encoding='utf-8')
    except Exception:
        return {}, 'READ_ERROR'

    header = text[:3000].upper()
    status = 'INCLUDE' if 'INCLUDE' in header else ('EXCLUDE' if 'EXCLUDE' in header else 'UNKNOWN')

    raw = parse_bold_fields(text)

    # Map labels to standard columns
    mapped = {}
    for label, value in raw.items():
        col = match_field(label, field_map)
        if col:
            if len(value) > 2000:
                continue
            if col == 'year' and not re.search(r'\b(19|20)\d{2}\b', value):
                continue
            if col not in mapped or len(value) > len(mapped[col]):
                mapped[col] = value

    # Supplement from citation fields
    for key in ['title', 'first_author', 'year', 'journal']:
        if key not in mapped or not mapped[key]:
            citation = raw.get('Citation', raw.get('Full citation', raw.get('Bibliographic Details', '')))
            if citation:
                parts = parse_citation_parts(citation)
                if key in parts and not mapped.get(key):
                    mapped[key] = parts[key]

    # Supplement from filename
    fn_author, fn_year = parse_filename_meta(filepath.name)
    if fn_author and not mapped.get('first_author'):
        mapped['first_author'] = fn_author
    if fn_year and not mapped.get('year'):
        mapped['year'] = fn_year

    return mapped, status


def merge_r1_r2(r1, r2):
    """Merge R1 (primary) and R2 (fallback)."""
    merged = {}
    for key in set(list(r1.keys()) + list(r2.keys())):
        v1 = (r1.get(key) or '').strip()
        v2 = (r2.get(key) or '').strip()
        empty = ('', 'nr', 'not reported', 'na', 'none', 'n/a')
        if v1 and v1.lower() not in empty:
            merged[key] = v1
        elif v2 and v2.lower() not in empty:
            merged[key] = v2
        else:
            merged[key] = v1 or v2
    return merged


def build_columns(config):
    """Build column definitions from config fields.

    Returns list of (key, display_name, width) tuples.
    """
    columns = [('study_id', 'Study ID', 6)]
    for field in get_fields(config):
        key = field["key"]
        label = field["label"]
        # Estimate column width from label length
        width = max(10, min(40, len(label) + 4))
        columns.append((key, label, width))
    return columns


def write_excel(included, excluded, columns, output_path, config):
    """Write formatted Excel workbook."""
    wb = Workbook()
    hfont = Font(name='Calibri', bold=True, size=9.5, color='FFFFFF')
    hfill = PatternFill(start_color='1B3A5C', fill_type='solid')
    afill = PatternFill(start_color='F2F7FB', fill_type='solid')
    wrap = Alignment(wrap_text=True, vertical='top')
    bdr = Border(
        left=Side('thin', 'B4C6E7'), right=Side('thin', 'B4C6E7'),
        top=Side('thin', 'B4C6E7'), bottom=Side('thin', 'B4C6E7'),
    )

    # Sheet 1: Included
    ws = wb.active
    ws.title = "Included Studies"

    for i, (_, disp, w) in enumerate(columns, 1):
        c = ws.cell(1, i, disp)
        c.font = hfont
        c.fill = hfill
        c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
        c.border = bdr
        ws.column_dimensions[get_column_letter(i)].width = w

    for r, (sid, data) in enumerate(sorted(included.items()), 2):
        for ci, (key, _, _) in enumerate(columns, 1):
            val = sid if key == 'study_id' else data.get(key, '')
            c = ws.cell(r, ci, str(val) if val else '')
            c.alignment = wrap
            c.border = bdr
            if r % 2 == 0:
                c.fill = afill

    ws.freeze_panes = 'E2'
    ws.auto_filter.ref = ws.dimensions

    # Sheet 2: Excluded
    ws2 = wb.create_sheet("Excluded Studies")
    eh = ['Study ID', 'Reason']
    rfill = PatternFill(start_color='C00000', fill_type='solid')
    for i, h in enumerate(eh, 1):
        c = ws2.cell(1, i, h)
        c.font = hfont
        c.fill = rfill
        c.border = bdr
    ws2.column_dimensions['A'].width = 10
    ws2.column_dimensions['B'].width = 55
    for r, (sid, reason) in enumerate(sorted(excluded.items()), 2):
        ws2.cell(r, 1, sid).border = bdr
        ws2.cell(r, 2, reason).border = bdr

    # Sheet 3: Field Coverage
    ws3 = wb.create_sheet("Field Coverage")
    ws3.cell(1, 1, "Field").font = Font(bold=True)
    ws3.cell(1, 2, "N").font = Font(bold=True)
    ws3.cell(1, 3, "%").font = Font(bold=True)
    ws3.column_dimensions['A'].width = 25
    ws3.column_dimensions['B'].width = 8
    ws3.column_dimensions['C'].width = 8
    total = len(included)
    for i, (key, disp, _) in enumerate(columns[1:], 2):
        n = sum(1 for d in included.values()
                if (d.get(key) or '').strip().lower() not in ('', 'nr', 'not reported', 'na', 'none', 'n/a'))
        pct = f"{n/total*100:.0f}%" if total else "0%"
        ws3.cell(i, 1, disp)
        ws3.cell(i, 2, n)
        ws3.cell(i, 3, pct)
        if total > 0:
            if n / total >= 0.5:
                ws3.cell(i, 3).font = Font(color='007A33', bold=True)
            elif n / total < 0.2:
                ws3.cell(i, 3).font = Font(color='C00000')

    # Sheet 4: Summary
    ws4 = wb.create_sheet("Summary")
    project_title = config.get("project", {}).get("title", "Scoping Review")
    summary = [
        (f"{project_title} — Narrative-Based Full Extraction", ""),
        ("", ""),
        ("Included", len(included)),
        ("Excluded", len(excluded)),
        ("Total columns", len(columns)),
        ("", ""),
        ("Method", "Parsed **Label:** Value pairs from raw narrative MD files"),
        ("Merge strategy", "R1 primary, R2 fallback for empty/NR fields"),
        ("Filename metadata", "First author + year extracted from filename as fallback"),
    ]
    for i, (l, v) in enumerate(summary, 1):
        ws4.cell(i, 1, l).font = Font(bold=(':' not in l and l != ''))
        if v != "":
            ws4.cell(i, 2, v)
    ws4.column_dimensions['A'].width = 50
    ws4.column_dimensions['B'].width = 15

    wb.save(output_path)
    print(f"Excel saved: {output_path}")


def main():
    config = load_config()
    project_title = config["project"]["title"]

    print("=" * 60)
    print(f"Collating: {project_title}")
    print("=" * 60)

    extractions_dir = get_path(config, "extractions")
    output_dir = get_path(config, "output")
    output_dir.mkdir(parents=True, exist_ok=True)

    r1_dir = extractions_dir / "reviewer1"
    r2_dir = extractions_dir / "reviewer2"

    if not r1_dir.exists():
        print(f"ERROR: Reviewer 1 directory not found: {r1_dir}")
        sys.exit(1)

    field_map = build_field_map(config)
    columns = build_columns(config)

    # Collect files
    r1_files = {get_study_number(f.name): f for f in r1_dir.iterdir() if f.name.endswith('_R1.md')}
    r2_files = {}
    if r2_dir.exists():
        r2_files = {get_study_number(f.name): f for f in r2_dir.iterdir() if f.name.endswith('_R2.md')}
    all_ids = sorted(set(r1_files.keys()) | set(r2_files.keys()))
    print(f"Found {len(all_ids)} studies ({len(r1_files)} R1, {len(r2_files)} R2)")

    # Get excluded study IDs from config (if specified)
    excluded_ids = set()
    excluded_reasons = {}
    for exc in config["scope"].get("excluded_studies", []):
        sid = exc.get("id")
        if sid:
            excluded_ids.add(sid)
            excluded_reasons[sid] = exc.get("reason", "Excluded")

    included = {}
    excluded = {}
    total_fields = 0

    for sid in all_ids:
        r1d, r1s = extract_study(r1_files[sid], field_map) if sid in r1_files else ({}, 'MISSING')
        r2d, r2s = extract_study(r2_files[sid], field_map) if sid in r2_files else ({}, 'MISSING')

        if sid in excluded_ids:
            excluded[sid] = excluded_reasons.get(sid, 'Excluded')
            continue

        # Check if extraction itself flagged as EXCLUDE
        if r1s == 'EXCLUDE' and r2s == 'EXCLUDE':
            excluded[sid] = 'Excluded by both reviewers'
            continue

        merged = merge_r1_r2(r1d, r2d)

        # Always set author/year from filename if not found
        fn_author, fn_year = parse_filename_meta(r1_files[sid].name) if sid in r1_files else (None, None)
        if not fn_author and sid in r2_files:
            fn_author, fn_year = parse_filename_meta(r2_files[sid].name)
        if fn_author and not merged.get('first_author'):
            merged['first_author'] = fn_author
        if fn_year and not merged.get('year'):
            merged['year'] = fn_year

        included[sid] = merged
        total_fields += len(merged)

    avg = total_fields / len(included) if included else 0
    print(f"\nIncluded: {len(included)}")
    print(f"Excluded: {len(excluded)}")
    print(f"Avg fields per study: {avg:.1f}")

    output_file = output_dir / "narrative_extraction.xlsx"
    write_excel(included, excluded, columns, output_file, config)

    # Print coverage summary
    print("\nField coverage (top/bottom 10):")
    total = len(included)
    coverage = []
    for key, disp, _ in columns[1:]:
        n = sum(1 for d in included.values()
                if (d.get(key) or '').strip().lower() not in ('', 'nr', 'not reported', 'na', 'none', 'n/a'))
        coverage.append((disp, n, n / total * 100 if total else 0))
    coverage.sort(key=lambda x: -x[1])
    print("  BEST:")
    for name, n, pct in coverage[:10]:
        print(f"    {name:30s}  {n:>4}  ({pct:.0f}%)")
    print("  WORST:")
    for name, n, pct in coverage[-10:]:
        print(f"    {name:30s}  {n:>4}  ({pct:.0f}%)")


if __name__ == '__main__':
    main()
