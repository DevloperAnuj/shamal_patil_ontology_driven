"""
Inference Engine
----------------
Combines ontology inference, fuzzy risk, and ML prediction into a single
predict() call. Loads the trained model and scaler from models/.

Prediction pipeline:
  1. Validate input
  2. Infer ontology features
  3. Compute fuzzy risk
  4. Merge all features → scale → ML predict
  5. Generate recommendation text
  6. Return structured result dict
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import joblib
import numpy as np

from src.logger import get_logger
from src.ontology_utils import infer_from_ontology
from src.fuzzy_risk import compute_fuzzy_risk

log = get_logger(__name__)

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"

# Feature order must match training order (X_onto columns)
FEATURE_ORDER = [
    "age",
    "bmi",
    "fasting_glucose",
    "hba1c",
    "family_history",
    "hypertension",
    "onto_high_risk_flag",
    "onto_risk_score",
]

REQUIRED_PATIENT_KEYS = [
    "age",
    "bmi",
    "fasting_glucose",
    "hba1c",
    "family_history",
    "hypertension",
]

VALID_RANGES = {
    "age": (0, 120),
    "bmi": (10, 70),
    "fasting_glucose": (30, 600),
    "hba1c": (2.0, 20.0),
    "family_history": (0, 1),
    "hypertension": (0, 1),
}


class FeatureCombiner:
    """Merges original + ontology + fuzzy features, then scales them."""

    def __init__(self, scaler):
        self.scaler = scaler

    def combine(self, patient: Dict[str, Any]) -> np.ndarray:
        onto = infer_from_ontology(patient)
        patient_enriched = {**patient, **onto}

        vec = [patient_enriched.get(k, 0) for k in FEATURE_ORDER]
        arr = np.array(vec, dtype=float).reshape(1, -1)
        return self.scaler.transform(arr)


class RecommendationGenerator:
    """Generates human-readable recommendation text from inference results."""

    LIFESTYLE_ADVICE = {
        "low": (
            "Maintain a balanced diet rich in fibre and low in refined sugars. "
            "Aim for 150 minutes of moderate aerobic exercise per week. "
            "Schedule annual HbA1c screening."
        ),
        "medium": (
            "Consult your physician for a glucose tolerance test. "
            "Reduce processed carbohydrates and increase physical activity to ≥30 min/day. "
            "Monitor fasting glucose quarterly."
        ),
        "high": (
            "Immediate physician consultation is strongly recommended. "
            "Medication and intensive lifestyle modification are likely needed. "
            "Monitor blood glucose daily."
        ),
    }

    def generate(
        self,
        risk_class: int,
        fuzzy_label: str,
        onto_result: Dict[str, Any],
    ) -> str:
        lines = []

        # Ontology-driven treatment recommendation
        treatments = onto_result.get("onto_treatments", [])
        risk_cls_name = onto_result.get("onto_risk_class", "Unknown")
        if treatments:
            lines.append(
                f"Ontology classification: {risk_cls_name}. "
                f"Recommended treatments: {', '.join(treatments)}."
            )

        # Fuzzy-driven lifestyle advice
        advice = self.LIFESTYLE_ADVICE.get(fuzzy_label, "")
        if advice:
            lines.append(f"Lifestyle advice ({fuzzy_label} fuzzy risk): {advice}")

        if risk_class == 1:
            lines.append(
                "ML model prediction: HIGH diabetes risk. "
                "Please seek professional medical advice promptly."
            )
        else:
            lines.append(
                "ML model prediction: LOW diabetes risk. "
                "Continue preventive care and regular check-ups."
            )

        return " | ".join(lines)


def _validate_patient(patient: Dict[str, Any]) -> None:
    """Raise ValueError if patient dict is missing or has out-of-range values."""
    missing = [k for k in REQUIRED_PATIENT_KEYS if k not in patient]
    if missing:
        raise ValueError(f"Missing required fields: {missing}")

    for key, (lo, hi) in VALID_RANGES.items():
        val = patient.get(key)
        if val is None:
            continue
        if not (lo <= float(val) <= hi):
            raise ValueError(
                f"Field '{key}' value {val} out of expected range [{lo}, {hi}]."
            )


def load_model_and_scaler():
    """Load the best ML model and scaler from models/.

    Returns:
        (model, scaler) tuple. Returns (None, None) if files not found.
    """
    model_path = MODELS_DIR / "diabetes_best_model.pkl"
    scaler_path = MODELS_DIR / "scaler.pkl"

    if not model_path.exists() or not scaler_path.exists():
        log.warning(
            "Model/scaler files not found in %s. "
            "Run the Colab notebook and place .pkl files in models/.",
            MODELS_DIR,
        )
        return None, None

    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)
    log.info("Model and scaler loaded from %s", MODELS_DIR)
    return model, scaler


# Module-level singletons
_model = None
_scaler = None
_combiner = None
_recommender = RecommendationGenerator()


def _ensure_loaded():
    global _model, _scaler, _combiner
    if _model is None:
        _model, _scaler = load_model_and_scaler()
        if _scaler is not None:
            _combiner = FeatureCombiner(_scaler)


def predict(patient: Dict[str, Any]) -> Dict[str, Any]:
    """Full inference pipeline.

    Args:
        patient: dict with keys: age, bmi, fasting_glucose, hba1c,
                 family_history (0/1), hypertension (0/1).

    Returns:
        dict with:
            risk_class          (int, 0 or 1)
            risk_probability    (float, 0–1)
            fuzzy_risk_score    (float, 0–1)
            fuzzy_risk_label    (str)
            onto_high_risk_flag (int)
            onto_risk_score     (float)
            onto_risk_class     (str)
            onto_rule_fired     (str)
            onto_treatments     (list[str])
            recommendation      (str)
    """
    _validate_patient(patient)
    _ensure_loaded()

    onto_result = infer_from_ontology(patient)
    fuzzy_result = compute_fuzzy_risk(
        glucose=patient["fasting_glucose"], hba1c=patient["hba1c"]
    )

    ml_model_loaded = _model is not None and _combiner is not None

    if ml_model_loaded:
        X = _combiner.combine(patient)
        risk_class = int(_model.predict(X)[0])
        proba = float(_model.predict_proba(X)[0][1])
    else:
        # Fallback: weighted combination of ontology + fuzzy when no model is available
        proba = (
            onto_result["onto_risk_score"] * 0.6
            + fuzzy_result["fuzzy_risk_score"] * 0.4
        )
        proba = round(float(proba), 4)
        risk_class = int(proba > 0.5)
        log.warning("No ML model loaded – using rule-based fallback (ontology 60%% + fuzzy 40%%).")

    recommendation = _recommender.generate(
        risk_class=risk_class,
        fuzzy_label=fuzzy_result["fuzzy_risk_label"],
        onto_result=onto_result,
    )

    return {
        "risk_class": risk_class,
        "risk_probability": round(proba, 4),
        "ml_model_used": ml_model_loaded,
        **fuzzy_result,
        **onto_result,
        "recommendation": recommendation,
    }
