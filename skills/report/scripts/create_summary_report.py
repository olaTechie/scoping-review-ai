#!/usr/bin/env python3
"""
Create Summary Report — generates a professionally formatted Word document
from clean coded JSON data.

Generalised from the AMR/AI scoping review create_summary_report_v2.py.
Reads project details and field definitions from scoping-review.yaml.
"""

import json
import sys
import datetime
from collections import Counter
from pathlib import Path

# Allow imports from lib/
SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_DIR = SCRIPT_DIR.parent.parent.parent
sys.path.insert(0, str(PLUGIN_DIR))

from lib.config import load_config, get_path, get_domains, get_fields

try:
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import nsdecls
    from docx.oxml import parse_xml
except ImportError:
    print("ERROR: python-docx is required. Install with: pip install python-docx")
    sys.exit(1)

# Colour palette
NAVY = RGBColor(0x1B, 0x3A, 0x5C)
DARK_BLUE = RGBColor(0x2F, 0x54, 0x96)
MED_BLUE = RGBColor(0x44, 0x72, 0xC4)
TEAL = RGBColor(0x00, 0x96, 0x88)
DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
MED_GRAY = RGBColor(0x66, 0x66, 0x66)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_shading(cell, color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_run(p, text, bold=False, italic=False, size=10, color=DARK_GRAY, font='Calibri'):
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.font.name = font
    return r


def heading(doc, text, level=1):
    p = doc.add_paragraph()
    if level == 1:
        p.paragraph_format.space_before = Pt(24)
        p.paragraph_format.space_after = Pt(8)
        add_run(p, text, bold=True, size=18, color=NAVY)
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'<w:bottom w:val="single" w:sz="8" w:space="2" w:color="4472C4"/>'
            f'</w:pBdr>'
        ))
    elif level == 2:
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        add_run(p, text, bold=True, size=14, color=DARK_BLUE)
    elif level == 3:
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        add_run(p, text, bold=True, size=11, color=MED_BLUE)


def body(doc, text, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = Pt(15)
    add_run(p, text, size=10.5)


def bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.first_line_indent = Cm(-0.4)
    if bold_prefix:
        add_run(p, "\u2022 ", size=10, color=MED_BLUE)
        add_run(p, bold_prefix, bold=True, size=10)
        add_run(p, f" \u2014 {text}", size=10)
    else:
        add_run(p, "\u2022 ", size=10, color=MED_BLUE)
        add_run(p, text, size=10)


def stat_table(doc, stats):
    t = doc.add_table(rows=2, cols=len(stats))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    colors = ["1B3A5C", "2F5496", "4472C4", "009688", "FF8F00"]
    light = ["E8EDF4", "EDF2F9", "EDF2F9", "E0F2F1", "FFF8E1"]
    for i, (label, value) in enumerate(stats):
        c = t.cell(0, i)
        set_shading(c, colors[i % len(colors)])
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_run(p, str(value), bold=True, size=22, color=WHITE)
        c2 = t.cell(1, i)
        set_shading(c2, light[i % len(light)])
        p2 = c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_run(p2, label, bold=True, size=8.5,
                color=RGBColor.from_string(colors[i % len(colors)]))
    doc.add_paragraph()


def data_table(doc, headers, rows, header_color="1B3A5C", col_widths=None):
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.cell(0, i)
        set_shading(c, header_color)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = WHITE
        r.font.name = 'Calibri'
    for ri, row_data in enumerate(rows, 1):
        for ci, val in enumerate(row_data):
            c = t.cell(ri, ci)
            if ri % 2 == 0:
                set_shading(c, "F2F2F2")
            p = c.paragraphs[0]
            r = p.add_run(str(val))
            r.font.size = Pt(9)
            r.font.color.rgb = DARK_GRAY
            r.font.name = 'Calibri'
    if col_widths:
        for row in t.rows:
            for i, w in enumerate(col_widths):
                if i < len(row.cells):
                    row.cells[i].width = Cm(w)
    # Table borders
    tbl = t._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else parse_xml(f'<w:tblPr {nsdecls("w")}/>')
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="4472C4"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="4472C4"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="4472C4"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="4472C4"/>'
        f'<w:insideH w:val="single" w:sz="2" w:space="0" w:color="D6E4F0"/>'
        f'<w:insideV w:val="single" w:sz="2" w:space="0" w:color="D6E4F0"/>'
        f'</w:tblBorders>'
    ))
    doc.add_paragraph()
    return t


def info_box(doc, title, content, color="009688"):
    t = doc.add_table(rows=1, cols=1)
    c = t.cell(0, 0)
    bg = "F0F8F6" if color == "009688" else "FFF8E1" if color == "FF8F00" else "EDF2F9"
    set_shading(c, bg)
    p = c.paragraphs[0]
    tc = (RGBColor(0x00, 0x69, 0x5C) if color == "009688"
          else RGBColor(0xE6, 0x5C, 0x00) if color == "FF8F00"
          else DARK_BLUE)
    add_run(p, f"{title}  ", bold=True, size=9.5, color=tc)
    add_run(p, content, size=9.5)
    tcPr = c._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{color}"/>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="D0D0D0"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="D0D0D0"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="D0D0D0"/>'
        f'</w:tcBorders>'
    ))
    doc.add_paragraph()


# ============================================================
# STATS HELPERS
# ============================================================

def count_field(data, field):
    return Counter(s.get(field) for s in data if s.get(field) is not None)


def count_array(data, field):
    c = Counter()
    for s in data:
        for v in (s.get(field) or []):
            c[v] += 1
    return c


# ============================================================
# BUILD DOCUMENT
# ============================================================

def main():
    config = load_config()
    project_title = config["project"]["title"]
    short_title = config["project"].get("short_title", project_title)
    authors = config["project"].get("authors", [])
    framework = config["project"].get("framework", "")
    reporting = config["project"].get("reporting", "")

    output_dir = get_path(config, "output")
    data_file = output_dir / "coded_clean.json"

    if not data_file.exists():
        print(f"ERROR: Data file not found: {data_file}")
        print("Run 'sr:clean' first to generate coded_clean.json")
        sys.exit(1)

    data = json.loads(data_file.read_text(encoding="utf-8"))
    N = len(data)

    print("=" * 60)
    print(f"Summary Report: {project_title}")
    print(f"Studies: {N}")
    print("=" * 60)

    # Compute common stats
    n_countries = len(set(s.get("country") for s in data if s.get("country")))
    years = [s["year"] for s in data if s.get("year")]
    year_min = min(years) if years else 0
    year_max = max(years) if years else 0

    # Build document
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)
    doc.styles['Normal'].font.name = 'Calibri'
    doc.styles['Normal'].font.size = Pt(10)

    # ---- TITLE PAGE ----
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(p, "DATA EXTRACTION\nSUMMARY REPORT", bold=True, size=30, color=NAVY)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(p2, "\u2501" * 40, size=14, color=MED_BLUE)

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_before = Pt(12)
    add_run(p3, project_title, size=18, color=DARK_BLUE)

    if authors:
        p4 = doc.add_paragraph()
        p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p4.paragraph_format.space_before = Pt(16)
        add_run(p4, ", ".join(authors), italic=True, size=12, color=MED_GRAY)

    if framework or reporting:
        p5 = doc.add_paragraph()
        p5.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p5.paragraph_format.space_before = Pt(12)
        parts = [x for x in [framework, reporting] if x]
        add_run(p5, "  \u2022  ".join(parts), italic=True, size=11, color=MED_GRAY)

    p6 = doc.add_paragraph()
    p6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(p6, "\u2501" * 40, size=14, color=MED_BLUE)

    for _ in range(3):
        doc.add_paragraph()
    p7 = doc.add_paragraph()
    p7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    year_range = f"{year_min}\u2013{year_max}" if year_min and year_max else "N/A"
    add_run(p7, f"{N} Studies  \u2022  {n_countries} Countries  \u2022  {year_range}\n",
            bold=True, size=11, color=NAVY)
    add_run(p7, f"Report Generated: {datetime.date.today().strftime('%d %B %Y')}",
            size=10, color=MED_GRAY)
    doc.add_page_break()

    # ---- 1. EXECUTIVE SUMMARY ----
    heading(doc, "1. Executive Summary")
    body(doc,
         f"This report summarises the data extraction findings from a scoping review: "
         f"\"{project_title}\". "
         f"{N} studies were coded across {len(get_domains(config))} domains covering "
         f"the fields defined in the extraction protocol.")

    stat_table(doc, [
        ("STUDIES", str(N)),
        ("COUNTRIES", str(n_countries)),
        ("YEAR RANGE", year_range),
        ("DOMAINS", str(len(get_domains(config)))),
        ("FIELDS", str(len(get_fields(config)))),
    ])
    doc.add_page_break()

    # ---- 2+ DOMAIN SECTIONS ----
    section_num = 2
    for domain in get_domains(config):
        heading(doc, f"{section_num}. {domain['name']}")

        domain_fields = [f for f in get_fields(config) if f.get("domain_id") == domain["id"]]

        for field in domain_fields:
            key = field["key"]
            field_type = field.get("type", "text")

            if field_type == "array":
                counts = count_array(data, key)
                if counts:
                    heading(doc, f"{section_num}.{domain_fields.index(field)+1} {field['label']}", level=2)
                    rows = [[item, n] for item, n in counts.most_common(10)]
                    data_table(doc, [field["label"], "N"], rows, col_widths=[8, 2])
            elif field_type in ("enum", "text"):
                counts = count_field(data, key)
                if counts and len(counts) <= 20:
                    heading(doc, f"{section_num}.{domain_fields.index(field)+1} {field['label']}", level=2)
                    total_for_field = sum(counts.values())
                    rows = [[item, n, f"{n/total_for_field*100:.1f}%"]
                            for item, n in counts.most_common(10)]
                    data_table(doc, [field["label"], "N", "%"], rows, col_widths=[6, 2, 2])
            elif field_type == "boolean":
                yes_count = sum(1 for s in data if s.get(key) is True)
                no_count = sum(1 for s in data if s.get(key) is False)
                if yes_count or no_count:
                    heading(doc, f"{section_num}.{domain_fields.index(field)+1} {field['label']}", level=2)
                    body(doc, f"Yes: {yes_count} ({yes_count/N*100:.1f}%)  |  "
                         f"No: {no_count} ({no_count/N*100:.1f}%)")

        section_num += 1
        doc.add_page_break()

    # ---- KEY FINDINGS ----
    heading(doc, f"{section_num}. Key Findings")
    body(doc,
         f"This scoping review covered {N} studies from {n_countries} countries "
         f"spanning {year_range}. Detailed findings are presented by domain above.")

    # Footer
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(p, "\u2501" * 30, size=10, color=MED_BLUE)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(p2, "End of Data Extraction Summary Report\n", italic=True, size=9, color=MED_GRAY)
    add_run(p2, f"{short_title}  \u2022  {N} Studies  \u2022  "
            f"{datetime.date.today().strftime('%B %Y')}", size=8, color=MED_GRAY)

    output_file = output_dir / "summary_report.docx"
    doc.save(str(output_file))
    print(f"Report saved: {output_file} ({output_file.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
