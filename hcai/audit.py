"""Utilities for turning a risk register into accountable actions."""

from __future__ import annotations

import pandas as pd


def risk_register_summary(register: pd.DataFrame) -> pd.DataFrame:
    """Prioritize open risks while preserving owners and required actions."""

    required = {
        "risk",
        "affected_group",
        "likelihood",
        "impact",
        "owner",
        "status",
        "mitigation",
    }
    missing = required - set(register.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    result = register.copy()
    for column in ["likelihood", "impact"]:
        if not result[column].between(1, 5).all():
            raise ValueError(f"{column} must be between 1 and 5")
    result["priority"] = result["likelihood"] * result["impact"]
    result["action_required"] = (result["status"] != "closed") & (
        result["priority"] >= 12
    )
    return result.sort_values(
        ["action_required", "priority"], ascending=[False, False]
    ).reset_index(drop=True)

