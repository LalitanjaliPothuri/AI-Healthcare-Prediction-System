import pytest

from healthcare_ai import ml


def test_predict_disease_basic():
    result = ml.predict_disease(age=50, systolic=130, sugar=150, cholesterol=200, bmi=28.0, symptom_load=4)
    assert hasattr(result, "disease")
    assert 0.0 <= result.risk_score <= 100.0
    assert result.severity in ("Low", "Moderate", "High")


def test_predict_outcome_basic():
    result = ml.predict_outcome(age=60, severity=6, oxygen=90, comorbidities=1)
    assert 0.0 <= result.recovery_probability <= 100.0
    assert isinstance(result.stay_days, float)
    assert result.icu_requirement in ("Likely", "Possible", "Unlikely")
