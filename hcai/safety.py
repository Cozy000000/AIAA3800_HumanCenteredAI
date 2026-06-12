"""Defensive-only toy safety helpers for the privacy and red-team lab."""

from __future__ import annotations

import re

import pandas as pd


SENSITIVE_PATTERNS = {
    "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "phone_like": re.compile(r"\b(?:\+?\d[\s-]?){9,14}\d\b"),
    "secret_like": re.compile(
        r"\b(?:api[_-]?key|password|secret)\s*[:=]\s*\S+", re.IGNORECASE
    ),
}


def detect_sensitive_patterns(texts: list[str]) -> pd.DataFrame:
    """Flag toy sensitive patterns without retaining the matching values."""

    rows = []
    for row_id, text in enumerate(texts):
        for category, pattern in SENSITIVE_PATTERNS.items():
            rows.append(
                {
                    "row_id": row_id,
                    "category": category,
                    "flagged": bool(pattern.search(str(text))),
                }
            )
    return pd.DataFrame(rows)


def threat_risk_score(
    likelihood: int, impact: int, detectability: int, reversibility: int
) -> int:
    """Return a transparent teaching score; not a substitute for judgment."""

    values = [likelihood, impact, detectability, reversibility]
    if any(value not in range(1, 6) for value in values):
        raise ValueError("all inputs must be integer scores from 1 to 5")
    return likelihood * impact + detectability + reversibility

