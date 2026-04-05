"""
Flask REST API
--------------
Endpoint: POST /predict
Request body (JSON):
  {
    "age": 55, "bmi": 28.5, "fasting_glucose": 140,
    "hba1c": 7.2, "family_history": 1, "hypertension": 0
  }

Response (JSON):
  { "risk_class": 1, "risk_probability": 0.83, "fuzzy_risk_score": 0.61, ... }

Run locally:
  python src/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flask import Flask, request, jsonify, render_template

from src.inference_engine import predict, REQUIRED_PATIENT_KEYS
from src.ontology_utils import reload_ontology
from src.logger import get_logger

log = get_logger(__name__)

app = Flask(__name__, template_folder=str(Path(__file__).resolve().parent.parent / "templates"))


@app.route("/", methods=["GET"])
def index():
    """Serve the web demo form."""
    try:
        return render_template("index.html")
    except Exception:
        return jsonify({"status": "ok", "message": "Diabetes Risk API is running. POST to /predict."}), 200


@app.route("/predict", methods=["POST"])
def predict_endpoint():
    """Run full inference pipeline for a patient record."""
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    missing = [k for k in REQUIRED_PATIENT_KEYS if k not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    try:
        # Cast to correct types
        patient = {
            "age": float(data["age"]),
            "bmi": float(data["bmi"]),
            "fasting_glucose": float(data["fasting_glucose"]),
            "hba1c": float(data["hba1c"]),
            "family_history": int(data["family_history"]),
            "hypertension": int(data["hypertension"]),
        }
        result = predict(patient)
        return jsonify(result), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        log.error("Internal error in /predict: %s", exc, exc_info=True)
        return jsonify({"error": "Internal server error."}), 500


@app.route("/ontology/reload", methods=["POST"])
def reload_ontology_endpoint():
    """Reload the OWL ontology at runtime (dynamic update demo)."""
    message = reload_ontology()
    return jsonify({"message": message}), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


if __name__ == "__main__":
    log.info("Starting Flask API on http://127.0.0.1:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
