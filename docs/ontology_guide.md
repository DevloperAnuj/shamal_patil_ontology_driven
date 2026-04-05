# Ontology Guide – Diabetes Ontology

File: `ontology/diabetes_ontology.owl`  
Format: RDF/XML (OWL 2)  
Base IRI: `http://www.semanticweb.org/diabetes`

---

## Classes

| Class | Description |
|---|---|
| Patient | A person under diabetes risk assessment or treatment |
| LabResult | A clinical laboratory result |
| RiskFactor | Parent class for risk classifications |
| HighRisk | Subclass of RiskFactor – HbA1c > 7.0 AND age > 50 |
| ObesityRisk | Subclass of RiskFactor – BMI > 40 |
| ModerateRisk | Subclass of RiskFactor – HbA1c 6.5–7.0 |
| Treatment | A therapeutic intervention |
| Symptom | A clinical symptom |

---

## Object Properties

| Property | Domain | Range | Description |
|---|---|---|---|
| has_lab_result | Patient | LabResult | Links patient to lab results |
| treated_by | Patient | Treatment | Links patient to treatment |
| has_symptom | Patient | Symptom | Links patient to symptoms |
| classified_as | Patient | RiskFactor | Links patient to risk classification |

---

## Data Properties

| Property | Domain | Range | Description |
|---|---|---|---|
| has_hba1c | Patient | xsd:float | HbA1c value (%) |
| has_glucose_value | Patient | xsd:float | Fasting glucose (mg/dL) |
| has_bmi | Patient | xsd:float | BMI (kg/m²) |
| has_age | Patient | xsd:integer | Age in years |

---

## SWRL Rules (defined conceptually; implemented in `src/ontology_utils.py`)

| Rule Name | Condition | Consequence |
|---|---|---|
| HighRisk_HbA1c_Age | HbA1c > 7.0 AND age > 50 | Patient → HighRisk |
| ObesityRisk_BMI | BMI > 40 | Patient → ObesityRisk |
| ModerateRisk_HbA1c | 6.5 ≤ HbA1c ≤ 7.0 | Patient → ModerateRisk |

---

## Key Individuals

### Risk Factors
- `RiskFactor_HighHbA1c` (HighRisk)
- `RiskFactor_Obesity` (ObesityRisk)

### Treatments
- `Treatment_Metformin` – first-line oral medication
- `Treatment_Insulin` – injectable therapy for advanced cases
- `Treatment_LifestyleModification` – diet, exercise, weight management
- `Treatment_GLP1Agonist` – injectable GLP-1 agonist (semaglutide)

### Symptoms
- `Symptom_Polyuria` – excessive urination
- `Symptom_Polydipsia` – excessive thirst

---

## Dynamic Reload

The ontology can be reloaded at runtime without restarting the application:

**Via CLI:**
```python
from src.ontology_utils import reload_ontology
print(reload_ontology())
```

**Via API:**
```bash
curl -X POST http://localhost:5000/ontology/reload
```

This allows a domain expert to update rules or add new individuals in Protégé, save the `.owl` file, and trigger a reload without any code changes.
