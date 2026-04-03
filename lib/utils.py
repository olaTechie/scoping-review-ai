#!/usr/bin/env python3
"""Shared utility functions."""

import re
import json
from pathlib import Path

def get_study_number(filename):
    """Extract study number from filename like 01_Diane2026_R1.md."""
    m = re.match(r"(\d+)_", str(filename))
    return int(m.group(1)) if m else None

def parse_bold_fields(text, max_val_len=400):
    """Extract **Label:** Value pairs from markdown."""
    fields = {}
    pattern = r'\*\*([^*]+?)\*\*\s*(.+?)(?=\n\*\*[^*]+?\*\*|\n#{1,3}\s|\n---|\Z)'
    for label, value in re.findall(pattern, text, re.DOTALL):
        label = label.strip().rstrip(':').strip()
        value = value.strip().lstrip(':').strip()
        value = re.sub(r'\n\s*\n', ' | ', value)
        value = re.sub(r'\n', ' ', value)
        value = re.sub(r'\s{2,}', ' ', value)
        if len(value) > max_val_len:
            value = value[:max_val_len] + "..."
        if label and value:
            fields[label] = value
    return fields

def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def save_json(data, path):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def progress_bar(current, total, label=""):
    pct = current / total * 100 if total else 0
    bar = "\u2588" * int(pct / 5) + "\u2591" * (20 - int(pct / 5))
    print(f"\r  {bar} {current}/{total} {label} ({pct:.0f}%)", end="", flush=True)
    if current == total:
        print()
