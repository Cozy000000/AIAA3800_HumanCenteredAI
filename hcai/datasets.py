"""Deterministic synthetic datasets used throughout the course."""

from __future__ import annotations

import itertools

import numpy as np
import pandas as pd


def make_admissions_data(n: int = 600, seed: int = 3800) -> pd.DataFrame:
    """Create a toy admissions dataset with intentional representation issues.

    The data is designed for auditing exercises, not as a realistic admissions
    model. Group membership affects measurement quality and model score so that
    students have concrete disparities to find.
    """

    rng = np.random.default_rng(seed)
    group = rng.choice(["A", "B"], size=n, p=[0.7, 0.3])
    region = np.where(
        group == "A",
        rng.choice(["urban", "rural"], size=n, p=[0.8, 0.2]),
        rng.choice(["urban", "rural"], size=n, p=[0.45, 0.55]),
    )
    latent = rng.normal(0, 1, size=n)
    measurement_noise = np.where(group == "A", 0.55, 0.9)
    measured_score = latent + rng.normal(0, measurement_noise)
    label_prob = 1 / (1 + np.exp(-(1.25 * latent - 0.15)))
    qualified = rng.binomial(1, label_prob)

    # The toy model relies on the noisier measurement and includes an
    # intentionally problematic group/region penalty for audit practice.
    raw = (
        1.35 * measured_score
        - 0.45 * (group == "B")
        - 0.25 * (region == "rural")
        + rng.normal(0, 0.45, size=n)
    )
    model_score = 1 / (1 + np.exp(-raw))
    missing_income = rng.random(n) < np.where(group == "A", 0.05, 0.19)
    income_proxy = 50 + 9 * latent + rng.normal(0, 8, size=n)
    income_proxy[missing_income] = np.nan

    return pd.DataFrame(
        {
            "case_id": np.arange(1, n + 1),
            "group": group,
            "region": region,
            "measured_score": measured_score.round(3),
            "income_proxy": income_proxy.round(2),
            "qualified": qualified,
            "model_score": model_score.round(4),
        }
    )


def make_preference_data(
    comparisons_per_pair: int = 30, seed: int = 3800
) -> pd.DataFrame:
    """Create pairwise preferences with legitimate disagreement across groups."""

    rng = np.random.default_rng(seed)
    items = ["concise", "detailed", "empathetic", "cautious"]
    utilities = {
        "group_a": {"concise": 1.4, "detailed": 0.4, "empathetic": 0.8, "cautious": 0.2},
        "group_b": {"concise": 0.1, "detailed": 0.8, "empathetic": 0.7, "cautious": 1.5},
    }
    rows: list[dict[str, object]] = []
    comparison_id = 0
    for group, group_utilities in utilities.items():
        for left, right in itertools.combinations(items, 2):
            probability_left = 1 / (
                1 + np.exp(-(group_utilities[left] - group_utilities[right]))
            )
            for _ in range(comparisons_per_pair):
                comparison_id += 1
                left_wins = int(rng.random() < probability_left)
                rows.append(
                    {
                        "comparison_id": comparison_id,
                        "annotator_group": group,
                        "left": left,
                        "right": right,
                        "winner": left if left_wins else right,
                    }
                )
    return pd.DataFrame(rows)


def make_collaboration_data(n: int = 500, seed: int = 3800) -> pd.DataFrame:
    """Create toy human/AI decisions including automation-bias cases."""

    rng = np.random.default_rng(seed)
    group = rng.choice(["A", "B"], n, p=[0.65, 0.35])
    truth = rng.binomial(1, 0.5, n)
    ai_correct = rng.random(n) < np.where(group == "A", 0.82, 0.68)
    human_correct = rng.random(n) < np.where(group == "A", 0.72, 0.75)
    ai_decision = np.where(ai_correct, truth, 1 - truth)
    human_decision = np.where(human_correct, truth, 1 - truth)

    # Humans adopt AI more often when it agrees with them, but still over-adopt
    # wrong AI suggestions in the disagreement cases.
    agreement = ai_decision == human_decision
    adopt_probability = np.where(agreement, 0.96, np.where(ai_correct, 0.70, 0.48))
    adopted_ai = rng.random(n) < adopt_probability
    final_decision = np.where(adopted_ai, ai_decision, human_decision)

    return pd.DataFrame(
        {
            "case_id": np.arange(1, n + 1),
            "group": group,
            "truth": truth,
            "ai_decision": ai_decision,
            "human_decision": human_decision,
            "adopted_ai": adopted_ai.astype(int),
            "final_decision": final_decision,
        }
    )

