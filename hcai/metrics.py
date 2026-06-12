"""Metrics that keep model behavior connected to human consequences."""

from __future__ import annotations

import numpy as np
import pandas as pd


def _validate_columns(data: pd.DataFrame, required: set[str]) -> None:
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")


def _validate_binary(values: pd.Series, name: str) -> None:
    if values.isna().any():
        raise ValueError(f"{name} must not contain missing values")
    if not values.isin([0, 1, False, True]).all():
        raise ValueError(f"{name} must contain only binary values")


def _validate_probability(values: pd.Series, name: str) -> None:
    numeric = pd.to_numeric(values, errors="coerce")
    if numeric.isna().any() or not np.isfinite(numeric.to_numpy()).all():
        raise ValueError(f"{name} must contain finite probability values")
    if not numeric.between(0, 1).all():
        raise ValueError(f"{name} values must be between 0 and 1")


def _validate_group(values: pd.Series, name: str) -> None:
    if values.isna().any():
        raise ValueError(f"{name} must not contain missing values")


def _complete_rate_gap(values: pd.Series) -> float:
    """Return a disparity gap only when every group has a defined rate."""

    if values.isna().any():
        return float("nan")
    return float(values.max() - values.min())


def _binary_rates(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    if len(y_true) == 0:
        return {
            "n": 0,
            "accuracy": np.nan,
            "selection_rate": np.nan,
            "tpr": np.nan,
            "fpr": np.nan,
        }
    tp = int(((y_true == 1) & (y_pred == 1)).sum())
    tn = int(((y_true == 0) & (y_pred == 0)).sum())
    fp = int(((y_true == 0) & (y_pred == 1)).sum())
    fn = int(((y_true == 1) & (y_pred == 0)).sum())
    positives = tp + fn
    negatives = tn + fp
    return {
        "n": len(y_true),
        "accuracy": (tp + tn) / len(y_true),
        "selection_rate": (tp + fp) / len(y_true),
        "tpr": tp / positives if positives else np.nan,
        "fpr": fp / negatives if negatives else np.nan,
    }


def fairness_report(
    data: pd.DataFrame,
    *,
    truth: str,
    score: str,
    group: str,
    threshold: float = 0.5,
) -> pd.DataFrame:
    """Report decision quality by group and attach system-level disparity gaps."""

    _validate_columns(data, {truth, score, group})
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1")
    if data.empty:
        return pd.DataFrame(
            columns=[
                "group",
                "n",
                "accuracy",
                "selection_rate",
                "tpr",
                "fpr",
                "demographic_parity_gap",
                "equalized_odds_gap",
            ]
        )
    _validate_binary(data[truth], truth)
    _validate_probability(data[score], score)
    _validate_group(data[group], group)

    rows = []
    for name, subset in data.groupby(group):
        y_true = subset[truth].to_numpy(dtype=int)
        y_pred = (subset[score].to_numpy(dtype=float) >= threshold).astype(int)
        rows.append({"group": name, **_binary_rates(y_true, y_pred)})
    report = pd.DataFrame(rows)

    dp_gap = _complete_rate_gap(report["selection_rate"])
    tpr_gap = _complete_rate_gap(report["tpr"])
    fpr_gap = _complete_rate_gap(report["fpr"])
    report["demographic_parity_gap"] = dp_gap
    report["equalized_odds_gap"] = (
        max(tpr_gap, fpr_gap) if np.isfinite([tpr_gap, fpr_gap]).all() else np.nan
    )
    return report.sort_values("group").reset_index(drop=True)


def expected_calibration_error(
    y_true: np.ndarray | pd.Series,
    probability: np.ndarray | pd.Series,
    n_bins: int = 10,
) -> float:
    """Calculate binary Expected Calibration Error using equal-width bins."""

    y = np.asarray(y_true, dtype=float)
    p = np.asarray(probability, dtype=float)
    if y.shape != p.shape:
        raise ValueError("y_true and probability must have the same shape")
    if y.size == 0:
        return float("nan")
    if n_bins < 1:
        raise ValueError("n_bins must be positive")
    if not np.isfinite(y).all() or not np.isin(y, [0, 1]).all():
        raise ValueError("y_true must contain only finite binary values")
    if not np.isfinite(p).all():
        raise ValueError("probability must contain only finite values")
    if np.any((p < 0) | (p > 1)):
        raise ValueError("probability values must be between 0 and 1")

    edges = np.linspace(0, 1, n_bins + 1)
    bin_ids = np.minimum(np.digitize(p, edges[1:], right=True), n_bins - 1)
    ece = 0.0
    for bin_id in range(n_bins):
        mask = bin_ids == bin_id
        if mask.any():
            ece += mask.mean() * abs(y[mask].mean() - p[mask].mean())
    return float(ece)


def selective_prediction_report(
    data: pd.DataFrame,
    *,
    truth: str,
    score: str,
    group: str,
    confidence_threshold: float = 0.7,
) -> pd.DataFrame:
    """Evaluate predictions retained after low-confidence cases are escalated."""

    _validate_columns(data, {truth, score, group})
    if not 0.5 <= confidence_threshold <= 1:
        raise ValueError("confidence_threshold must be between 0.5 and 1")
    if data.empty:
        return pd.DataFrame(
            columns=[
                "group",
                "n",
                "coverage",
                "escalation_rate",
                "selective_risk",
                "escalated_cases",
            ]
        )
    _validate_binary(data[truth], truth)
    _validate_probability(data[score], score)
    _validate_group(data[group], group)
    rows = []
    for name, subset in data.groupby(group):
        probability = subset[score].to_numpy(dtype=float)
        confidence = np.maximum(probability, 1 - probability)
        retained = confidence >= confidence_threshold
        y_true = subset[truth].to_numpy(dtype=int)[retained]
        y_pred = (probability[retained] >= 0.5).astype(int)
        risk = float((y_true != y_pred).mean()) if retained.any() else np.nan
        rows.append(
            {
                "group": name,
                "n": len(subset),
                "coverage": retained.mean(),
                "escalation_rate": 1 - retained.mean(),
                "selective_risk": risk,
                "escalated_cases": int((~retained).sum()),
            }
        )
    return pd.DataFrame(rows).sort_values("group").reset_index(drop=True)


def collaboration_report(data: pd.DataFrame, group: str = "group") -> pd.DataFrame:
    """Evaluate whether human-AI collaboration improves decisions appropriately."""

    required = {
        group,
        "truth",
        "ai_decision",
        "human_decision",
        "adopted_ai",
        "final_decision",
    }
    _validate_columns(data, required)
    if data.empty:
        return pd.DataFrame(
            columns=[
                "group",
                "n",
                "ai_accuracy",
                "human_accuracy",
                "team_accuracy",
                "adopt_correct_ai_rate",
                "adopt_wrong_ai_rate",
            ]
        )
    for column in required - {group}:
        _validate_binary(data[column], column)
    _validate_group(data[group], group)
    rows = []
    for name, subset in data.groupby(group):
        ai_correct = subset["ai_decision"] == subset["truth"]
        human_correct = subset["human_decision"] == subset["truth"]
        final_correct = subset["final_decision"] == subset["truth"]
        disagreement = subset["ai_decision"] != subset["human_decision"]
        wrong_ai_disagreement = disagreement & ~ai_correct
        correct_ai_disagreement = disagreement & ai_correct
        rows.append(
            {
                "group": name,
                "n": len(subset),
                "ai_accuracy": ai_correct.mean(),
                "human_accuracy": human_correct.mean(),
                "team_accuracy": final_correct.mean(),
                "adopt_correct_ai_rate": subset.loc[
                    correct_ai_disagreement, "adopted_ai"
                ].mean(),
                "adopt_wrong_ai_rate": subset.loc[
                    wrong_ai_disagreement, "adopted_ai"
                ].mean(),
            }
        )
    return pd.DataFrame(rows).sort_values("group").reset_index(drop=True)
