"""
CLI Interface
-------------
Interactive command-line tool for diabetes risk prediction.

Usage:
    python src/cli_interface.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project root is on path when running as script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.inference_engine import predict
from src.logger import get_logger

log = get_logger(__name__)

FIELDS = [
    ("age", "Age (years)", float, 0, 120),
    ("bmi", "BMI (kg/m²)", float, 10.0, 70.0),
    ("fasting_glucose", "Fasting glucose (mg/dL)", float, 30.0, 600.0),
    ("hba1c", "HbA1c (%)", float, 2.0, 20.0),
    ("family_history", "Family history of diabetes? (0=No, 1=Yes)", int, 0, 1),
    ("hypertension", "Hypertension? (0=No, 1=Yes)", int, 0, 1),
]


def _prompt(label: str, dtype, lo, hi):
    while True:
        raw = input(f"  {label}: ").strip()
        try:
            val = dtype(raw)
        except ValueError:
            print(f"  [!] Expected a number. Try again.")
            continue
        if not (lo <= val <= hi):
            print(f"  [!] Value must be between {lo} and {hi}. Try again.")
            continue
        return val


def run_cli():
    print("\n" + "=" * 60)
    print("  Diabetes Risk Prediction – Ontology + Fuzzy + ML")
    print("=" * 60)
    print("  Enter patient data below (type 'quit' to exit)\n")

    patient = {}
    for key, label, dtype, lo, hi in FIELDS:
        patient[key] = _prompt(label, dtype, lo, hi)

    print("\n  Running inference ...")
    try:
        result = predict(patient)
    except Exception as exc:
        log.error("Prediction failed: %s", exc)
        print(f"\n  [ERROR] {exc}")
        return

    print("\n" + "-" * 60)
    print(f"  Risk classification : {'HIGH' if result['risk_class'] else 'LOW'}")
    print(f"  ML probability      : {result['risk_probability']:.2%}")
    print(f"  Fuzzy risk score    : {result['fuzzy_risk_score']:.4f} ({result['fuzzy_risk_label']})")
    print(f"  Ontology flag       : {'Yes' if result['onto_high_risk_flag'] else 'No'} ({result['onto_risk_class']})")
    print(f"  Rule fired          : {result['onto_rule_fired']}")
    print(f"  Suggested treatments: {', '.join(result['onto_treatments'])}")
    print(f"\n  Recommendation:\n  {result['recommendation']}")
    print("-" * 60 + "\n")


if __name__ == "__main__":
    while True:
        run_cli()
        again = input("  Predict another patient? (y/n): ").strip().lower()
        if again != "y":
            print("  Goodbye.")
            break
