"""
Mock Diabetes Dataset Generator
--------------------------------
Generates 2000 synthetic patient records with ontology-simulated features
and a deterministic continuous risk score for ground-truth labelling.

Usage:
    python src/mock_data_generator.py
"""

import numpy as np
import pandas as pd
from faker import Faker
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

SEED = 42
N_ROWS = 2000


def generate_dataset(n: int = N_ROWS, seed: int = SEED) -> pd.DataFrame:
    np.random.seed(seed)
    Faker.seed(seed)

    rng = np.random.default_rng(seed)

    age = rng.integers(20, 80, size=n).astype(float)
    bmi = np.round(rng.normal(27.5, 5.5, size=n).clip(16, 50), 1)
    fasting_glucose = np.round(rng.normal(105, 30, size=n).clip(60, 300), 1)
    hba1c = np.round(rng.normal(6.0, 1.2, size=n).clip(4.0, 14.0), 1)
    family_history = rng.integers(0, 2, size=n)
    hypertension = rng.integers(0, 2, size=n)

    # --- Ontology-simulated features (mirror SWRL rules) ---
    onto_high_risk_flag = ((hba1c > 7.0) & (age > 50)).astype(int)
    onto_risk_score = np.clip((hba1c - 5.0) / 7.0, 0.0, 1.0).round(4)

    # --- Ground-truth continuous risk (never seen by model as a feature) ---
    true_risk_continuous = np.clip(
        (hba1c - 5.0) / 5.0 + bmi / 50.0, 0.0, 1.0
    ).round(4)

    # Binary label
    risk = (true_risk_continuous > 0.6).astype(int)

    df = pd.DataFrame(
        {
            "age": age,
            "bmi": bmi,
            "fasting_glucose": fasting_glucose,
            "hba1c": hba1c,
            "family_history": family_history,
            "hypertension": hypertension,
            "onto_high_risk_flag": onto_high_risk_flag,
            "onto_risk_score": onto_risk_score,
            "true_risk_continuous": true_risk_continuous,
            "risk": risk,
        }
    )
    return df


def verify_dataset(df: pd.DataFrame) -> None:
    minority_pct = df["risk"].mean() * 100
    print(f"Rows          : {len(df)}")
    print(f"Null values   : {df.isnull().sum().sum()}")
    print(f"Class balance : {minority_pct:.1f}% positive (risk=1)")
    assert df.isnull().sum().sum() == 0, "Dataset contains nulls"
    assert minority_pct > 30, f"Minority class too small: {minority_pct:.1f}%"
    print("Verification passed.")


if __name__ == "__main__":
    df = generate_dataset()
    verify_dataset(df)
    out_path = DATA_DIR / "mock_diabetes_data.csv"
    df.to_csv(out_path, index=False)
    print(f"Saved -> {out_path}")
