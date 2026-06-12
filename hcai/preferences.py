"""Simple and auditable tools for pairwise preferences and pluralism."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize


def validate_pairwise_preferences(data: pd.DataFrame) -> None:
    """Raise a useful error when pairwise comparison data is malformed."""

    required = {"left", "right", "winner"}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    if data.empty:
        raise ValueError("preference data must not be empty")
    if (data["left"] == data["right"]).any():
        raise ValueError("left and right items must differ")
    valid_winner = (data["winner"] == data["left"]) | (
        data["winner"] == data["right"]
    )
    if not valid_winner.all():
        raise ValueError("winner must equal left or right")


def fit_bradley_terry(data: pd.DataFrame, regularization: float = 0.1) -> pd.Series:
    """Fit Bradley-Terry utilities and center them at zero.

    The implementation is intentionally compact so students can inspect all
    modeling assumptions. L2 regularization handles separated comparisons.
    """

    validate_pairwise_preferences(data)
    if not np.isfinite(regularization) or regularization < 0:
        raise ValueError("regularization must be finite and non-negative")
    items = sorted(set(data["left"]) | set(data["right"]))
    index = {item: i for i, item in enumerate(items)}
    left = data["left"].map(index).to_numpy()
    right = data["right"].map(index).to_numpy()
    left_wins = (data["winner"] == data["left"]).to_numpy(dtype=float)

    def objective(utilities: np.ndarray) -> tuple[float, np.ndarray]:
        difference = utilities[left] - utilities[right]
        probability = 1 / (1 + np.exp(-np.clip(difference, -30, 30)))
        eps = 1e-12
        loss = -np.sum(
            left_wins * np.log(probability + eps)
            + (1 - left_wins) * np.log(1 - probability + eps)
        )
        loss += regularization * np.sum(utilities**2)

        residual = probability - left_wins
        gradient = np.zeros_like(utilities)
        np.add.at(gradient, left, residual)
        np.add.at(gradient, right, -residual)
        gradient += 2 * regularization * utilities
        return float(loss), gradient

    result = minimize(
        lambda x: objective(x)[0],
        np.zeros(len(items)),
        jac=lambda x: objective(x)[1],
        method="BFGS",
    )
    if not result.success:
        raise RuntimeError(f"Bradley-Terry fit failed: {result.message}")
    centered = result.x - result.x.mean()
    return pd.Series(centered, index=items, name="utility").sort_values(ascending=False)


def aggregate_group_utilities(
    group_utilities: pd.DataFrame,
    method: str = "mean",
    weights: dict[str, float] | None = None,
) -> pd.Series:
    """Aggregate item-by-group utilities with explicit social-choice rules."""

    if group_utilities.empty:
        raise ValueError("group_utilities must not be empty")
    numeric = group_utilities.apply(pd.to_numeric, errors="coerce")
    if numeric.isna().any().any() or not np.isfinite(numeric.to_numpy()).all():
        raise ValueError("group_utilities must contain only finite values")
    if method == "mean":
        return numeric.mean(axis=1).sort_values(ascending=False)
    if method == "maximin":
        return numeric.min(axis=1).sort_values(ascending=False)
    if method == "weighted":
        if weights is None:
            raise ValueError("weights are required for weighted aggregation")
        missing = set(group_utilities.columns) - set(weights)
        if missing:
            raise ValueError(f"missing weights for groups: {sorted(missing)}")
        weight_series = pd.Series(weights, dtype=float)[group_utilities.columns]
        if (
            not np.isfinite(weight_series.to_numpy()).all()
            or (weight_series < 0).any()
            or weight_series.sum() <= 0
        ):
            raise ValueError("weights must be finite, non-negative, and have a positive sum")
        normalized = weight_series / weight_series.sum()
        return numeric.mul(normalized, axis=1).sum(axis=1).sort_values(
            ascending=False
        )
    raise ValueError("method must be one of: mean, maximin, weighted")
