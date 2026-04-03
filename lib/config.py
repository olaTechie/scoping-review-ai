#!/usr/bin/env python3
"""Load and validate scoping-review.yaml configuration."""

import yaml
import sys
from pathlib import Path

def find_config(start_dir=None):
    """Find scoping-review.yaml in current or parent directories."""
    d = Path(start_dir or ".").resolve()
    for _ in range(5):
        cfg = d / "scoping-review.yaml"
        if cfg.exists():
            return cfg
        d = d.parent
    return None

def load_config(path=None):
    """Load and validate config. Returns dict."""
    if path is None:
        path = find_config()
    if path is None:
        print("ERROR: scoping-review.yaml not found.")
        print("Run 'sr:init' to create one, or specify path.")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    validate(config)
    return config

def validate(config):
    """Validate required fields exist."""
    required = ["project", "scope", "extraction", "paths"]
    for key in required:
        if key not in config:
            raise ValueError(f"Missing required config section: {key}")
    if "title" not in config["project"]:
        raise ValueError("Missing project.title")
    if "domains" not in config["extraction"]:
        raise ValueError("Missing extraction.domains")
    if "pdfs" not in config["paths"]:
        raise ValueError("Missing paths.pdfs")

def get_domains(config):
    """Return list of domain dicts from config."""
    return config["extraction"]["domains"]

def get_fields(config):
    """Return flat list of all field dicts across all domains."""
    fields = []
    for domain in get_domains(config):
        for f in domain.get("fields", []):
            f["domain_id"] = domain["id"]
            f["domain_name"] = domain["name"]
            fields.append(f)
    return fields

def get_exclusion_criteria(config):
    """Return list of exclusion criterion dicts."""
    return config["scope"].get("exclusion_criteria", [])

def get_path(config, key):
    """Return resolved path from config."""
    return Path(config["paths"].get(key, f"./{key}/")).resolve()
