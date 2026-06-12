import numpy as np
import pandas as pd
import pytest

from hcai.datasets import make_admissions_data, make_collaboration_data
from hcai.metrics import (
    collaboration_report,
    expected_calibration_error,
    fairness_report,
    selective_prediction_report,
)


def test_fairness_report_contains_group_gaps():
    report = fairness_report(
        make_admissions_data(200), truth="qualified", score="model_score", group="group"
    )
    assert set(report["group"]) == {"A", "B"}
    assert report["demographic_parity_gap"].between(0, 1).all()
    assert report["equalized_odds_gap"].between(0, 1).all()


def test_fairness_report_validates_inputs():
    with pytest.raises(ValueError, match="missing columns"):
        fairness_report(pd.DataFrame({"x": [1]}), truth="y", score="p", group="g")
    with pytest.raises(ValueError, match="threshold"):
        fairness_report(
            make_admissions_data(10),
            truth="qualified",
            score="model_score",
            group="group",
            threshold=2,
        )


def test_fairness_report_handles_empty_and_single_group_extremes():
    empty = pd.DataFrame(columns=["truth", "score", "group"])
    assert fairness_report(empty, truth="truth", score="score", group="group").empty

    single = pd.DataFrame(
        {"truth": [0, 0, 0], "score": [1.0, 1.0, 1.0], "group": ["A", "A", "A"]}
    )
    report = fairness_report(single, truth="truth", score="score", group="group")
    assert report.iloc[0]["selection_rate"] == 1.0
    assert report.iloc[0]["fpr"] == 1.0
    assert np.isnan(report.iloc[0]["equalized_odds_gap"])


def test_fairness_and_selective_reports_reject_missing_probabilities():
    invalid = pd.DataFrame({"truth": [1], "score": [np.nan], "group": ["A"]})
    with pytest.raises(ValueError, match="finite probability"):
        fairness_report(invalid, truth="truth", score="score", group="group")
    with pytest.raises(ValueError, match="finite probability"):
        selective_prediction_report(invalid, truth="truth", score="score", group="group")


def test_expected_calibration_error_perfect_example():
    y = np.array([0, 0, 1, 1])
    p = np.array([0.0, 0.0, 1.0, 1.0])
    assert expected_calibration_error(y, p, n_bins=2) == pytest.approx(0.0)
    assert np.isnan(expected_calibration_error([], []))
    with pytest.raises(ValueError, match="finite"):
        expected_calibration_error([1], [np.nan])


def test_selective_prediction_reduces_coverage():
    data = make_admissions_data(200)
    low = selective_prediction_report(
        data,
        truth="qualified",
        score="model_score",
        group="group",
        confidence_threshold=0.6,
    )
    high = selective_prediction_report(
        data,
        truth="qualified",
        score="model_score",
        group="group",
        confidence_threshold=0.8,
    )
    assert (high["coverage"] <= low["coverage"]).all()


def test_collaboration_report_has_appropriate_reliance_fields():
    report = collaboration_report(make_collaboration_data(200))
    assert set(report["group"]) == {"A", "B"}
    assert report["team_accuracy"].between(0, 1).all()
    assert report["adopt_wrong_ai_rate"].between(0, 1).all()
