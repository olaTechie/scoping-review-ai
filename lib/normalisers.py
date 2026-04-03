#!/usr/bin/env python3
"""Shared normalisation functions for cleaning coded data."""

import re

NOISE_LABELS = {
    "unknown", "nr", "not reported", "not specified", "n/a", "na",
    "none", "null", "other", "unspecified", "mixed", "",
}

def is_noise(val):
    return val.lower().strip() in NOISE_LABELS if val else True

def match_first(text, rules, default=None):
    """Apply first matching regex rule, return mapped value."""
    lower = text.lower().strip()
    for pattern, label in rules:
        if re.search(pattern, lower):
            return label
    return default

# --- Common normalisers (work across any review topic) ---

COUNTRY_MAP = {
    "usa": "United States", "us": "United States", "united states": "United States",
    "uk": "United Kingdom", "united kingdom": "United Kingdom", "england": "United Kingdom",
    "south korea": "South Korea", "republic of korea": "South Korea",
}

WHO_REGION_MAP = {
    "United States": "AMR", "Canada": "AMR", "Brazil": "AMR",
    "United Kingdom": "EUR", "Germany": "EUR", "France": "EUR", "Spain": "EUR",
    "Switzerland": "EUR", "Netherlands": "EUR", "Italy": "EUR", "Belgium": "EUR",
    "Sweden": "EUR", "Denmark": "EUR", "Turkey": "EUR", "Israel": "EUR",
    "Belarus": "EUR",
    "China": "WPR", "Japan": "WPR", "South Korea": "WPR", "Taiwan": "WPR",
    "Australia": "WPR", "Singapore": "WPR", "Vietnam": "WPR",
    "India": "SEAR", "Thailand": "SEAR",
    "Iran": "EMR", "Qatar": "EMR", "Iraq": "EMR", "Pakistan": "EMR",
    "South Africa": "AFR", "Nigeria": "AFR", "Botswana": "AFR",
}

INCOME_MAP = {
    "United States": "HIC", "United Kingdom": "HIC", "Germany": "HIC",
    "France": "HIC", "Japan": "HIC", "Canada": "HIC", "Australia": "HIC",
    "Switzerland": "HIC", "Spain": "HIC", "South Korea": "HIC", "Taiwan": "HIC",
    "Israel": "HIC", "Italy": "HIC", "Netherlands": "HIC", "Belgium": "HIC",
    "Sweden": "HIC", "Denmark": "HIC", "Singapore": "HIC", "Qatar": "HIC",
    "China": "UMIC", "Brazil": "UMIC", "Turkey": "UMIC", "Iran": "UMIC",
    "Thailand": "UMIC", "Iraq": "UMIC", "South Africa": "UMIC", "Belarus": "UMIC",
    "India": "LMIC", "Vietnam": "LMIC", "Pakistan": "LMIC", "Nigeria": "LMIC",
    "Botswana": "UMIC",
}

MODEL_ABBREVIATIONS = {
    "random forest": "RF", "logistic regression": "LR",
    "support vector machine": "SVM", "gradient boosting": "GBM",
    "decision tree": "DT", "naive bayes": "NB",
    "k-nearest": "kNN", "neural network": "NN",
    "deep neural": "DNN", "convolutional neural": "CNN",
    "recurrent neural": "RNN",
}

def norm_country(val):
    if not val:
        return None
    lower = val.lower().strip()
    if is_noise(lower):
        return None
    if lower in COUNTRY_MAP:
        return COUNTRY_MAP[lower]
    for key, name in COUNTRY_MAP.items():
        if key in lower:
            return name
    return val.strip() if len(val) <= 30 else None

def infer_who_region(country):
    return WHO_REGION_MAP.get(country)

def infer_income(country):
    return INCOME_MAP.get(country)

def norm_model(val):
    if not val:
        return None
    lower = val.lower().strip()
    for phrase, abbrev in MODEL_ABBREVIATIONS.items():
        if phrase in lower:
            return abbrev
    return val.strip() if len(val) <= 25 else None

def clean_array(arr, normaliser):
    if not isinstance(arr, list):
        return None
    cleaned = []
    seen = set()
    for item in arr:
        normed = normaliser(str(item))
        if normed and normed not in seen:
            cleaned.append(normed)
            seen.add(normed)
    return cleaned if cleaned else None
