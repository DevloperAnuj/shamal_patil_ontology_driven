"""
Unit Tests – Inference Pipeline
---------------------------------
Run with:   pytest tests/ -v
"""

import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.ontology_utils import infer_from_ontology, reload_ontology, list_classes
from src.fuzzy_risk import compute_fuzzy_risk
from src.inference_engine import predict, _validate_patient


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def high_risk_patient():
    return {
        "age": 60.0,
        "bmi": 32.0,
        "fasting_glucose": 180.0,
        "hba1c": 8.5,
        "family_history": 1,
        "hypertension": 1,
    }


@pytest.fixture()
def low_risk_patient():
    return {
        "age": 30.0,
        "bmi": 22.0,
        "fasting_glucose": 90.0,
        "hba1c": 5.2,
        "family_history": 0,
        "hypertension": 0,
    }


@pytest.fixture()
def borderline_patient():
    return {
        "age": 48.0,
        "bmi": 27.0,
        "fasting_glucose": 125.0,
        "hba1c": 6.8,
        "family_history": 0,
        "hypertension": 1,
    }


# ---------------------------------------------------------------------------
# Ontology tests
# ---------------------------------------------------------------------------

class TestOntologyUtils:
    def test_infer_high_risk_flag(self, high_risk_patient):
        result = infer_from_ontology(high_risk_patient)
        assert result["onto_high_risk_flag"] == 1
        assert result["onto_risk_class"] == "HighRisk"

    def test_infer_low_risk_flag(self, low_risk_patient):
        result = infer_from_ontology(low_risk_patient)
        assert result["onto_high_risk_flag"] == 0
        assert result["onto_risk_class"] == "LowRisk"

    def test_onto_risk_score_range(self, high_risk_patient):
        result = infer_from_ontology(high_risk_patient)
        assert 0.0 <= result["onto_risk_score"] <= 1.0

    def test_obesity_risk_rule(self):
        patient = {
            "age": 45.0, "bmi": 42.0, "fasting_glucose": 110.0,
            "hba1c": 6.0, "family_history": 0, "hypertension": 0,
        }
        result = infer_from_ontology(patient)
        assert result["onto_risk_class"] == "ObesityRisk"
        assert result["onto_high_risk_flag"] == 1

    def test_moderate_risk_rule(self, borderline_patient):
        result = infer_from_ontology(borderline_patient)
        assert result["onto_risk_class"] == "ModerateRisk"

    def test_treatments_returned(self, high_risk_patient):
        result = infer_from_ontology(high_risk_patient)
        assert isinstance(result["onto_treatments"], list)
        assert len(result["onto_treatments"]) >= 1

    def test_ontology_reload(self):
        msg = reload_ontology()
        assert isinstance(msg, str)
        assert len(msg) > 0

    def test_list_classes(self):
        classes = list_classes()
        # Either returns proper class list (owlready2 present) or empty list
        assert isinstance(classes, list)


# ---------------------------------------------------------------------------
# Fuzzy risk tests
# ---------------------------------------------------------------------------

class TestFuzzyRisk:
    def test_high_glucose_high_score(self):
        result = compute_fuzzy_risk(glucose=250, hba1c=9.0)
        assert result["fuzzy_risk_score"] > 0.5
        assert result["fuzzy_risk_label"] in ("medium", "high")

    def test_normal_values_low_score(self):
        result = compute_fuzzy_risk(glucose=90, hba1c=5.0)
        assert result["fuzzy_risk_score"] < 0.5

    def test_borderline_glucose_mid_score(self):
        result = compute_fuzzy_risk(glucose=140, hba1c=6.5)
        # Should not be extreme in either direction
        assert 0.0 < result["fuzzy_risk_score"] < 1.0

    def test_score_in_range(self):
        for glucose in [70, 100, 126, 180, 260]:
            for hba1c in [4.5, 5.7, 6.5, 7.5, 9.0]:
                r = compute_fuzzy_risk(glucose, hba1c)
                assert 0.0 <= r["fuzzy_risk_score"] <= 1.0

    def test_label_consistency(self):
        r = compute_fuzzy_risk(glucose=90, hba1c=4.5)
        assert r["fuzzy_risk_label"] in ("low", "medium", "high")

    def test_output_keys(self):
        r = compute_fuzzy_risk(glucose=140, hba1c=7.0)
        assert "fuzzy_risk_score" in r
        assert "fuzzy_risk_label" in r


# ---------------------------------------------------------------------------
# Inference engine tests
# ---------------------------------------------------------------------------

class TestInferenceEngine:
    def test_predict_returns_all_keys(self, high_risk_patient):
        result = predict(high_risk_patient)
        expected_keys = [
            "risk_class", "risk_probability", "fuzzy_risk_score",
            "fuzzy_risk_label", "onto_high_risk_flag", "onto_risk_score",
            "onto_risk_class", "onto_rule_fired", "onto_treatments",
            "recommendation",
        ]
        for key in expected_keys:
            assert key in result, f"Missing key: {key}"

    def test_risk_class_binary(self, high_risk_patient):
        result = predict(high_risk_patient)
        assert result["risk_class"] in (0, 1)

    def test_risk_probability_in_range(self, high_risk_patient):
        result = predict(high_risk_patient)
        assert 0.0 <= result["risk_probability"] <= 1.0

    def test_recommendation_is_string(self, high_risk_patient):
        result = predict(high_risk_patient)
        assert isinstance(result["recommendation"], str)
        assert len(result["recommendation"]) > 10

    def test_low_risk_patient(self, low_risk_patient):
        result = predict(low_risk_patient)
        assert result["onto_high_risk_flag"] == 0

    def test_borderline_patient(self, borderline_patient):
        result = predict(borderline_patient)
        assert result["onto_risk_class"] == "ModerateRisk"

    def test_validation_missing_field(self):
        with pytest.raises(ValueError, match="Missing required fields"):
            _validate_patient({"age": 50, "bmi": 25})

    def test_validation_out_of_range(self):
        with pytest.raises(ValueError, match="out of expected range"):
            _validate_patient({
                "age": 200, "bmi": 25, "fasting_glucose": 110,
                "hba1c": 6.0, "family_history": 0, "hypertension": 0,
            })

    def test_predict_edge_case_max_values(self):
        patient = {
            "age": 120.0, "bmi": 70.0, "fasting_glucose": 600.0,
            "hba1c": 14.0, "family_history": 1, "hypertension": 1,
        }
        result = predict(patient)
        assert result["risk_class"] == 1  # must predict high risk at extremes

    def test_predict_edge_case_min_values(self):
        patient = {
            "age": 20.0, "bmi": 18.0, "fasting_glucose": 70.0,
            "hba1c": 4.5, "family_history": 0, "hypertension": 0,
        }
        result = predict(patient)
        assert result["risk_class"] == 0  # must predict low risk at minimums
