import pandas as pd
import pytest

from hcai.audit import risk_register_summary
from hcai.datasets import make_preference_data
from hcai.preferences import (
    aggregate_group_utilities,
    fit_bradley_terry,
    validate_pairwise_preferences,
)
from hcai.safety import detect_sensitive_patterns, threat_risk_score


def test_bradley_terry_fits_all_items():
    preferences = make_preference_data(comparisons_per_pair=12)
    utilities = fit_bradley_terry(preferences)
    assert set(utilities.index) == {"cautious", "concise", "detailed", "empathetic"}
    assert utilities.mean() == pytest.approx(0.0, abs=1e-7)


def test_preference_validation_rejects_invalid_winner():
    invalid = pd.DataFrame({"left": ["a"], "right": ["b"], "winner": ["c"]})
    with pytest.raises(ValueError, match="winner"):
        validate_pairwise_preferences(invalid)


def test_pluralistic_aggregation_methods_differ():
    utilities = pd.DataFrame(
        {"majority": [5.0, 2.0], "minority": [-5.0, 1.0]}, index=["x", "y"]
    )
    assert aggregate_group_utilities(utilities, "mean").index[0] == "y"
    assert aggregate_group_utilities(utilities, "maximin").index[0] == "y"
    weighted = aggregate_group_utilities(
        utilities, "weighted", {"majority": 0.9, "minority": 0.1}
    )
    assert weighted.index[0] == "x"


def test_pluralistic_aggregation_rejects_missing_values_and_weights():
    utilities = pd.DataFrame({"A": [1.0, float("nan")], "B": [0.0, 2.0]})
    with pytest.raises(ValueError, match="finite"):
        aggregate_group_utilities(utilities)
    valid = pd.DataFrame({"A": [1.0], "B": [0.0]})
    with pytest.raises(ValueError, match="finite"):
        aggregate_group_utilities(
            valid, "weighted", {"A": float("nan"), "B": 1.0}
        )


def test_bradley_terry_rejects_negative_regularization():
    with pytest.raises(ValueError, match="regularization"):
        fit_bradley_terry(make_preference_data(2), regularization=-1)


def test_sensitive_detector_does_not_return_secret_value():
    text = "contact alice@example.org; api_key=toy-not-real"
    report = detect_sensitive_patterns([text])
    assert report["flagged"].any()
    assert text not in report.to_string()
    assert threat_risk_score(3, 5, 2, 4) == 21


def test_risk_register_prioritizes_open_high_risk():
    register = pd.DataFrame(
        [
            {
                "risk": "high",
                "affected_group": "A",
                "likelihood": 4,
                "impact": 4,
                "owner": "lead",
                "status": "open",
                "mitigation": "pause",
            },
            {
                "risk": "low",
                "affected_group": "B",
                "likelihood": 1,
                "impact": 2,
                "owner": "lead",
                "status": "open",
                "mitigation": "monitor",
            },
        ]
    )
    result = risk_register_summary(register)
    assert result.iloc[0]["risk"] == "high"
    assert bool(result.iloc[0]["action_required"])
