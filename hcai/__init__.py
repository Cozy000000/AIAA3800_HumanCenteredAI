"""Small, inspectable utilities for the AIAA3800 Human-Centered AI labs."""

from .audit import risk_register_summary
from .datasets import (
    make_admissions_data,
    make_collaboration_data,
    make_preference_data,
)
from .metrics import (
    collaboration_report,
    expected_calibration_error,
    fairness_report,
    selective_prediction_report,
)
from .preferences import (
    aggregate_group_utilities,
    fit_bradley_terry,
    validate_pairwise_preferences,
)
from .safety import detect_sensitive_patterns, threat_risk_score

__all__ = [
    "aggregate_group_utilities",
    "collaboration_report",
    "detect_sensitive_patterns",
    "expected_calibration_error",
    "fairness_report",
    "fit_bradley_terry",
    "make_admissions_data",
    "make_collaboration_data",
    "make_preference_data",
    "risk_register_summary",
    "selective_prediction_report",
    "threat_risk_score",
    "validate_pairwise_preferences",
]

