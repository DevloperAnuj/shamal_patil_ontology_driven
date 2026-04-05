# Flask API Guide

Base URL: `http://localhost:5000`

Start server: `python src/app.py`

---

## Endpoints

### `GET /`
Serves the web demo form (`templates/index.html`).

---

### `POST /predict`
Run the full inference pipeline for a patient.

**Request body (JSON):**
```json
{
  "age": 55,
  "bmi": 28.5,
  "fasting_glucose": 140,
  "hba1c": 7.2,
  "family_history": 1,
  "hypertension": 0
}
```

**Response (200 OK):**
```json
{
  "risk_class": 1,
  "risk_probability": 0.83,
  "fuzzy_risk_score": 0.6123,
  "fuzzy_risk_label": "high",
  "onto_high_risk_flag": 1,
  "onto_risk_score": 0.3143,
  "onto_risk_class": "HighRisk",
  "onto_rule_fired": "HighRisk_HbA1c_Age",
  "onto_treatments": ["Metformin", "Lifestyle Modification"],
  "recommendation": "Ontology classification: HighRisk. ..."
}
```

**Error responses:**
- `400` – Missing fields or validation error
- `500` – Internal server error

**cURL example:**
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"age":55,"bmi":28.5,"fasting_glucose":140,"hba1c":7.2,"family_history":1,"hypertension":0}'
```

---

### `POST /ontology/reload`
Reload the OWL ontology at runtime (dynamic update).

**Response:**
```json
{"message": "Ontology reloaded successfully. Classes: Patient, LabResult, ..."}
```

---

### `GET /health`
Health check.

**Response:** `{"status": "healthy"}`

---

## Field Validation

| Field | Type | Valid Range |
|---|---|---|
| age | float | 0–120 |
| bmi | float | 10–70 |
| fasting_glucose | float | 30–600 |
| hba1c | float | 2.0–20.0 |
| family_history | int | 0 or 1 |
| hypertension | int | 0 or 1 |
