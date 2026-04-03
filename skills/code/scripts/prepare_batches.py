#!/usr/bin/env python3
"""
Prepare batches for Haiku coding agents.
Reads raw narrative markdown extraction files (R1 primary, R2 fallback)
and outputs batch text files with all narrative data per study.

Generalised from the AMR/AI scoping review prepare_batches.py.
Reads paths and configuration from scoping-review.yaml via lib/config.py.
"""

import re
import sys
from pathlib import Path

# Allow imports from lib/
SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_DIR = SCRIPT_DIR.parent.parent.parent
sys.path.insert(0, str(PLUGIN_DIR))

from lib.config import load_config, get_path
from lib.utils import get_study_number, parse_bold_fields


def parse_fields(text, max_val_len=400):
    """Extract **Label:** Value pairs from raw markdown."""
    return parse_bold_fields(text, max_val_len=max_val_len)


def serialize_study(study_id, r1_path, r2_path, max_val=200):
    """Read raw markdown, extract fields, merge R1+R2, serialize."""
    r1_fields = {}
    r2_fields = {}
    r1_fn_author, r1_fn_year = None, None

    if r1_path:
        text = r1_path.read_text(encoding='utf-8')
        r1_fields = parse_fields(text, max_val_len=max_val)
        m = re.match(r'\d+_([A-Za-z]+\d?)_?(\d{4})?_R1\.md', r1_path.name)
        if m:
            r1_fn_author = m.group(1)
        m2 = re.search(r'(\d{4})', r1_path.name)
        if m2:
            r1_fn_year = m2.group(1)

    if r2_path:
        text = r2_path.read_text(encoding='utf-8')
        r2_fields = parse_fields(text, max_val_len=max_val)

    # Merge: R1 primary, R2 fallback
    all_keys = sorted(set(list(r1_fields.keys()) + list(r2_fields.keys())))
    merged = {}
    empty = {'', 'nr', 'not reported', 'na', 'none', 'n/a'}
    for k in all_keys:
        v1 = r1_fields.get(k, '').strip()
        v2 = r2_fields.get(k, '').strip()
        if v1 and v1.lower() not in empty:
            merged[k] = v1
        elif v2 and v2.lower() not in empty:
            merged[k] = v2

    # Add filename metadata
    if r1_fn_author:
        merged.setdefault('_fn_author', r1_fn_author)
    if r1_fn_year:
        merged.setdefault('_fn_year', r1_fn_year)

    # Serialize
    lines = [f"Study ID: {study_id}"]
    for k, v in sorted(merged.items()):
        lines.append(f"{k}: {v}")
    return "\n".join(lines)


def main():
    config = load_config()
    project_title = config["project"]["title"]

    print("=" * 60)
    print(f"Preparing batches: {project_title}")
    print("=" * 60)

    extractions_dir = get_path(config, "extractions")
    output_dir = get_path(config, "output")

    r1_dir = extractions_dir / "reviewer1"
    r2_dir = extractions_dir / "reviewer2"
    batch_dir = output_dir / "batches"
    batch_dir.mkdir(parents=True, exist_ok=True)

    if not r1_dir.exists():
        print(f"ERROR: Reviewer 1 directory not found: {r1_dir}")
        sys.exit(1)

    # Collect files
    r1_files = {get_study_number(f.name): f for f in r1_dir.iterdir() if f.name.endswith('_R1.md')}
    r2_files = {}
    if r2_dir.exists():
        r2_files = {get_study_number(f.name): f for f in r2_dir.iterdir() if f.name.endswith('_R2.md')}

    # Get excluded study IDs from config (if specified)
    excluded_ids = set()
    for exc in config["scope"].get("excluded_studies", []):
        sid = exc.get("id")
        if sid:
            excluded_ids.add(sid)

    # Get included study IDs
    included = sorted(
        sid for sid in set(r1_files.keys()) | set(r2_files.keys())
        if sid not in excluded_ids
    )
    print(f"Included studies: {len(included)}")

    # Serialize all
    serialized = {}
    for sid in included:
        serialized[sid] = serialize_study(sid, r1_files.get(sid), r2_files.get(sid))

    # Read batch budget from config (default 250K chars ~ 60K tokens)
    batch_char_budget = config.get("coding", {}).get("batch_char_budget", 250_000)

    # Split into batches by character budget
    batches = []
    current_ids = []
    current_chars = 0
    for sid in included:
        study_len = len(serialized[sid])
        if current_chars + study_len > batch_char_budget and current_ids:
            batch_text = "\n\n===STUDY===\n\n".join(serialized[s] for s in current_ids)
            batches.append((current_ids[:], batch_text))
            current_ids = []
            current_chars = 0
        current_ids.append(sid)
        current_chars += study_len
    if current_ids:
        batch_text = "\n\n===STUDY===\n\n".join(serialized[s] for s in current_ids)
        batches.append((current_ids[:], batch_text))

    # Write batch files
    for idx, (batch_ids, batch_text) in enumerate(batches, 1):
        out = batch_dir / f"batch_{idx:02d}.txt"
        out.write_text(batch_text, encoding='utf-8')
        print(f"Batch {idx}: {len(batch_ids)} studies ({batch_ids[0]}-{batch_ids[-1]}), {len(batch_text)} chars")

    print(f"\nTotal batches: {len(batches)}")
    print(f"Batch directory: {batch_dir}")


if __name__ == '__main__':
    main()
