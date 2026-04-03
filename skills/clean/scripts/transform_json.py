#!/usr/bin/env python3
"""
Transform coded JSON — normalise all verbose fields to clean categories.
Reads raw JSON, applies field-specific normalisers, writes clean JSON + CSV.

Generalised from the AMR/AI scoping review transform_json.py.
Reads configuration and custom normalisation rules from scoping-review.yaml.
"""

import json
import re
import csv
import sys
from pathlib import Path

# Allow imports from lib/
SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_DIR = SCRIPT_DIR.parent.parent.parent
sys.path.insert(0, str(PLUGIN_DIR))

from lib.config import load_config, get_path, get_fields
from lib.normalisers import (
    is_noise, match_first, norm_country, infer_who_region, infer_income,
    norm_model, clean_array, NOISE_LABELS
)


# ============================================================
# BUILT-IN NORMALISER RULES
# ============================================================

VALIDATION_RULES = [
    (r'both.*internal.*external|internal.*external|external.*internal', "Both"),
    (r'external', "External"),
    (r'cross.valid|k.fold|\d+.fold|loocv|leave.one', "Cross-validation"),
    (r'internal|hold.out|split|bootstrap', "Internal"),
    (r'prosp', "Prospective"),
    (r'none|no valid', "None"),
]

DESIGN_RULES = [
    (r'rct|randomis|randomiz|clinical trial', "RCT"),
    (r'prosp', "Prospective"),
    (r'retro', "Retrospective"),
    (r'cross.sect', "Cross-sectional"),
    (r'case.control', "Case-control"),
    (r'comput|in.silico|simulation|bioinform', "Computational"),
    (r'diagnost.*accur|sensitivity.*specific', "Diagnostic accuracy"),
    (r'cohort', "Cohort"),
    (r'prediction.*model|classification.*model|model.*develop', "Model development"),
]

SETTING_RULES = [
    (r'comput|in.silico|simulation|bioinform', "Computational"),
    (r'multi.hospital|multi.centre|multi.center|multi.site|multicentre', "Multi-site hospital"),
    (r'tertiary|university hospital|academic.*hospital|teaching', "Tertiary hospital"),
    (r'hospital|clinical|icu|ward', "Hospital"),
    (r'laborator|microbiol.*lab|diagnostic.*lab', "Laboratory"),
    (r'communit|primary care|outpatient', "Community"),
    (r'database|registry|electronic.*record|ehr', "Database / EHR"),
    (r'surveillance|network|public.*health', "Surveillance network"),
]


def norm_validation(val):
    if not val:
        return None
    if val.upper() in ("NR", "N/A", "NA"):
        return None
    result = match_first(val, VALIDATION_RULES)
    return result or (val if len(val) <= 20 else None)


def norm_design(val):
    if not val or not val.strip():
        return None
    result = match_first(val, DESIGN_RULES)
    if result:
        return result
    if val.startswith("**") or val.startswith("-"):
        return None
    return val if len(val) <= 25 else None


def norm_setting(val):
    if not val or not val.strip():
        return None
    result = match_first(val, SETTING_RULES)
    return result or (val if len(val) <= 30 else None)


def norm_funding_type(val):
    if not val:
        return None
    lower = val.lower().strip()
    if lower in ("nr", "n/a", "na", "not reported"):
        return None
    if re.search(r'industry|pharma|commercial|company', lower):
        return "Industry"
    if re.search(r'government|nih|nsf|niaid|wellcome|mrc|public|grant|national.*inst', lower):
        return "Public"
    if re.search(r'mixed|both', lower):
        return "Mixed"
    if re.search(r'none|no fund|unfunded|self', lower):
        return "None"
    if len(val) > 20:
        return "Public"
    return val


def norm_income(val):
    if not val:
        return None
    lower = val.lower().strip()
    if "hic" in lower or "high" in lower:
        return "HIC"
    if "umic" in lower or "upper.middle" in lower or "upper-middle" in lower:
        return "UMIC"
    if "lmic" in lower or "lower.middle" in lower or "lower-middle" in lower:
        return "LMIC"
    if "lic" in lower or lower == "low":
        return "LIC"
    if "mixed" in lower:
        return "Mixed"
    return val if len(val) <= 10 else None


def norm_best_model(val):
    if not val:
        return None
    if val.lower().strip() == "no":
        return None
    return norm_model(val) or (val if len(val) <= 30 else None)


def norm_guideline(val):
    if not val:
        return None
    lower = val.lower().strip()
    guidelines = {
        "tripod": "TRIPOD", "probast": "PROBAST", "consort": "CONSORT-AI",
        "stard": "STARD", "mi-claim": "MI-CLAIM", "mi_claim": "MI-CLAIM",
        "strobe": "STROBE",
    }
    for key, label in guidelines.items():
        if key in lower:
            return label
    if any(w in lower for w in ("none", "not ", "no ")):
        return None
    return val if len(val) <= 20 else None


def norm_maturity_label(val):
    if not val:
        return None
    lower = val.lower().strip()
    stages = [
        (["routine", "deploy"], "Routine use"),
        (["cds", "decision support", "integration"], "CDS integration"),
        (["prospective", "clinical valid"], "Prospective evaluation"),
        (["external"], "External validation"),
        (["internal", "dev", "early"], "Internal validation"),
        (["proof", "concept", "bench", "research"], "Proof of concept"),
    ]
    for keywords, label in stages:
        if any(k in lower for k in keywords):
            return label
    return val if len(val) <= 25 else None


def load_custom_rules(config):
    """Load custom normalisation rules from config."""
    rules = {}
    cleaning = config.get("cleaning", {})
    for field_name, field_rules in cleaning.get("normalisation_rules", {}).items():
        compiled = [(r["pattern"], r["label"]) for r in field_rules]
        rules[field_name] = compiled
    return rules


# ============================================================
# MAIN TRANSFORM
# ============================================================

def transform_study(study, config, custom_rules):
    """Apply all normalisers to a single study."""
    t = dict(study)

    # Built-in string normalisers
    builtin_normalisers = {
        "validation": norm_validation,
        "design": norm_design,
        "setting": norm_setting,
        "funding_type": norm_funding_type,
        "income": norm_income,
        "best_model": norm_best_model,
        "reporting_guideline": norm_guideline,
        "maturity_label": norm_maturity_label,
        "country": norm_country,
    }

    for field_key, normaliser in builtin_normalisers.items():
        if field_key in study:
            t[field_key] = normaliser(study.get(field_key))

    # Infer WHO region and income from country
    country = t.get("country")
    if country:
        if not t.get("who_region"):
            region = infer_who_region(country)
            if region:
                t["who_region"] = region
        if not t.get("income"):
            income = infer_income(country)
            if income:
                t["income"] = income

    # Array fields — normalise model names
    if "models" in study:
        t["models"] = clean_array(study.get("models"), norm_model)

    # Apply custom rules from config
    for field_name, rules in custom_rules.items():
        val = study.get(field_name)
        if val and isinstance(val, str):
            result = match_first(val, rules)
            if result:
                t[field_name] = result

    return t


def write_csv(studies, path):
    """Write flat CSV from studies."""
    if not studies:
        return
    keys = list(studies[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(keys)
        for s in studies:
            row = []
            for k in keys:
                v = s.get(k)
                if isinstance(v, list):
                    row.append("; ".join(str(x) for x in v))
                elif isinstance(v, bool):
                    row.append("Yes" if v else "No")
                elif v is None:
                    row.append("")
                else:
                    row.append(v)
            writer.writerow(row)


def main():
    config = load_config()
    project_title = config["project"]["title"]

    print("=" * 60)
    print(f"Data Transformation: {project_title}")
    print("=" * 60)

    output_dir = get_path(config, "output")
    input_file = output_dir / "coded.json"
    output_json = output_dir / "coded_clean.json"
    output_csv = output_dir / "coded_clean.csv"

    if not input_file.exists():
        print(f"ERROR: Input file not found: {input_file}")
        print("Run 'sr:code' first to generate coded.json")
        sys.exit(1)

    data = json.loads(input_file.read_text(encoding="utf-8"))
    print(f"Input: {len(data)} studies from {input_file.name}")

    custom_rules = load_custom_rules(config)
    if custom_rules:
        print(f"Custom rules: {len(custom_rules)} fields")

    # Transform
    cleaned = [transform_study(s, config, custom_rules) for s in data]

    # Stats
    print(f"\nField coverage after cleaning:")
    key_fields = [f["key"] for f in get_fields(config)][:20]  # Show first 20
    for field in key_fields:
        before = sum(1 for s in data if s.get(field) is not None and s.get(field) != [] and s.get(field) != "")
        after = sum(1 for s in cleaned if s.get(field) is not None and s.get(field) != [] and s.get(field) != "")
        print(f"  {field:25s}  {before:>3} -> {after:>3} non-null")

    # Write outputs
    output_json.write_text(json.dumps(cleaned, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nJSON: {output_json} ({output_json.stat().st_size // 1024} KB)")

    write_csv(cleaned, output_csv)
    print(f"CSV:  {output_csv} ({output_csv.stat().st_size // 1024} KB)")

    # Copy to additional targets if configured
    for target_key in config.get("cleaning", {}).get("copy_targets", []):
        target = Path(target_key).resolve()
        if target.parent.exists():
            target.write_text(json.dumps(cleaned, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Updated: {target}")

    print("\nDone!")


if __name__ == "__main__":
    main()
