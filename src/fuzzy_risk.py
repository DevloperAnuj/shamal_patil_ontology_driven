"""
Fuzzy Risk Inference System
----------------------------
Implements a Mamdani-style fuzzy inference system using scikit-fuzzy.

Inputs  : fasting_glucose (mg/dL), hba1c (%)
Output  : fuzzy_risk score in [0, 1]

Membership functions are designed to match ADA clinical thresholds:
  - Glucose normal < 100, elevated 100-125, high >= 126
  - HbA1c  normal < 5.7, elevated 5.7-6.4, high >= 6.5
"""

from __future__ import annotations

import numpy as np
from src.logger import get_logger

log = get_logger(__name__)

try:
    import skfuzzy as fuzz
    from skfuzzy import control as ctrl
    _SKFUZZY_AVAILABLE = True
except ImportError:
    _SKFUZZY_AVAILABLE = False
    log.warning("scikit-fuzzy not installed – fuzzy features will use fallback formula.")


def _build_fuzzy_system():
    """Construct and return the Mamdani FIS control system."""
    # --- Universe of discourse ---
    glucose_universe = np.arange(60, 301, 1, dtype=float)
    hba1c_universe = np.arange(4.0, 14.1, 0.1)
    risk_universe = np.arange(0.0, 1.01, 0.01)

    # --- Antecedents & consequent ---
    glucose = ctrl.Antecedent(glucose_universe, "glucose")
    hba1c = ctrl.Antecedent(hba1c_universe, "hba1c")
    risk = ctrl.Consequent(risk_universe, "risk")

    # --- Membership functions: glucose ---
    glucose["low"] = fuzz.trapmf(glucose_universe, [60, 60, 90, 100])
    glucose["normal"] = fuzz.trimf(glucose_universe, [90, 100, 126])
    glucose["high"] = fuzz.trapmf(glucose_universe, [100, 126, 300, 300])

    # --- Membership functions: HbA1c ---
    hba1c["normal"] = fuzz.trapmf(hba1c_universe, [4.0, 4.0, 5.5, 5.7])
    hba1c["elevated"] = fuzz.trimf(hba1c_universe, [5.5, 6.0, 6.5])
    hba1c["high"] = fuzz.trapmf(hba1c_universe, [6.0, 6.5, 14.0, 14.0])

    # --- Membership functions: risk output ---
    risk["low"] = fuzz.trapmf(risk_universe, [0.0, 0.0, 0.2, 0.4])
    risk["medium"] = fuzz.trimf(risk_universe, [0.3, 0.5, 0.7])
    risk["high"] = fuzz.trapmf(risk_universe, [0.6, 0.8, 1.0, 1.0])

    # --- Rules ---
    rules = [
        ctrl.Rule(glucose["low"] & hba1c["normal"], risk["low"]),
        ctrl.Rule(glucose["normal"] & hba1c["normal"], risk["low"]),
        ctrl.Rule(glucose["normal"] & hba1c["elevated"], risk["medium"]),
        ctrl.Rule(glucose["high"] & hba1c["normal"], risk["medium"]),
        ctrl.Rule(glucose["high"] & hba1c["elevated"], risk["medium"]),
        ctrl.Rule(glucose["high"] & hba1c["high"], risk["high"]),
        ctrl.Rule(glucose["normal"] & hba1c["high"], risk["high"]),
        ctrl.Rule(glucose["low"] & hba1c["elevated"], risk["medium"]),
        ctrl.Rule(glucose["low"] & hba1c["high"], risk["medium"]),
    ]

    system = ctrl.ControlSystem(rules)
    return ctrl.ControlSystemSimulation(system)


# Module-level singleton
_fis = None


def _get_fis():
    global _fis
    if _fis is None and _SKFUZZY_AVAILABLE:
        _fis = _build_fuzzy_system()
    return _fis


def _fallback_risk(glucose: float, hba1c: float) -> float:
    """Simple formula used when scikit-fuzzy is unavailable."""
    g_norm = min(max((glucose - 60) / 240, 0.0), 1.0)
    h_norm = min(max((hba1c - 4.0) / 10.0, 0.0), 1.0)
    return round((g_norm + h_norm) / 2, 4)


def compute_fuzzy_risk(glucose: float, hba1c: float) -> dict:
    """Run fuzzy inference and return score and linguistic label.

    Args:
        glucose: fasting glucose in mg/dL (60–300)
        hba1c  : HbA1c percentage (4.0–14.0)

    Returns:
        dict with:
            fuzzy_risk_score  (float, 0–1)
            fuzzy_risk_label  (str: 'low' | 'medium' | 'high')
    """
    glucose = float(np.clip(glucose, 60, 300))
    hba1c = float(np.clip(hba1c, 4.0, 14.0))

    fis = _get_fis()
    if fis is None:
        score = _fallback_risk(glucose, hba1c)
        log.debug("Fuzzy fallback used. score=%.4f", score)
    else:
        try:
            fis.input["glucose"] = glucose
            fis.input["hba1c"] = round(hba1c, 1)
            fis.compute()
            score = round(float(fis.output["risk"]), 4)
        except Exception as exc:
            log.warning("Fuzzy compute error: %s – using fallback", exc)
            score = _fallback_risk(glucose, hba1c)

    label = "low" if score < 0.35 else ("medium" if score < 0.65 else "high")

    return {"fuzzy_risk_score": score, "fuzzy_risk_label": label}
