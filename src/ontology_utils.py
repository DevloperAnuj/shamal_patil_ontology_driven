"""
Ontology Utilities
------------------
Loads the diabetes OWL ontology via owlready2 and exposes a Python-side
rule engine that mirrors the SWRL rules defined in Protégé.

Key capability: the ontology can be reloaded at runtime (dynamic update)
without restarting the application.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Any
import urllib.parse

from src.logger import get_logger

log = get_logger(__name__)

OWL_PATH = Path(__file__).resolve().parent.parent / "ontology" / "diabetes_ontology.owl"

# Lazy singleton – populated on first load
_ontology = None
_onto_module = None


def _load_owlready2():
    """Import owlready2 lazily to allow graceful fallback."""
    try:
        import owlready2
        return owlready2
    except ImportError:
        return None


def load_ontology(force_reload: bool = False):
    """Load (or reload) the OWL ontology from disk.

    Args:
        force_reload: if True, close existing world and reload from file.

    Returns:
        The owlready2 ontology object, or None if owlready2 is unavailable.
    """
    global _ontology, _onto_module

    owlready2 = _load_owlready2()
    if owlready2 is None:
        log.warning("owlready2 not installed – ontology features disabled.")
        return None

    if _ontology is not None and not force_reload:
        return _ontology

    if not OWL_PATH.exists():
        log.error("OWL file not found: %s", OWL_PATH)
        return None

    try:
        # owlready2 on Windows requires file:// (two slashes) + forward-slash path.
        # file:/// (three slashes) makes it prepend a leading / to the drive letter.
        import shutil, tempfile
        tmp_dir = Path(tempfile.gettempdir()) / "diabetes_onto"
        tmp_dir.mkdir(exist_ok=True)
        tmp_owl = tmp_dir / "diabetes_ontology.owl"
        shutil.copy2(OWL_PATH, tmp_owl)
        owl_uri = "file://" + tmp_owl.as_posix()
        world = owlready2.World()
        _ontology = world.get_ontology(owl_uri).load()
        _onto_module = owlready2
        log.info("Ontology loaded from %s (%d classes)", OWL_PATH, len(list(_ontology.classes())))
    except Exception as exc:
        log.error("Failed to load ontology: %s", exc)
        _ontology = None

    return _ontology


def list_classes() -> list[str]:
    """Return names of all classes in the loaded ontology."""
    onto = load_ontology()
    if onto is None:
        return []
    return [cls.name for cls in onto.classes()]


def list_individuals(class_name: str) -> list[str]:
    """Return individual names for a given class."""
    onto = load_ontology()
    if onto is None:
        return []
    cls = onto.search_one(iri=f"*#{class_name}")
    if cls is None:
        return []
    return [ind.name for ind in cls.instances()]


# ---------------------------------------------------------------------------
# Python-side rule engine (mirrors SWRL rules)
# Rules are evaluated in priority order; first match wins for risk class.
# ---------------------------------------------------------------------------

RULES = [
    {
        "name": "HighRisk_HbA1c_Age",
        "description": "Patient with HbA1c > 7.0 AND age > 50 → HighRisk",
        "condition": lambda p: p.get("hba1c", 0) > 7.0 and p.get("age", 0) > 50,
        "risk_class": "HighRisk",
        "flag": 1,
    },
    {
        "name": "ObesityRisk_BMI",
        "description": "Patient with BMI > 40 → ObesityRisk (also HighRisk)",
        "condition": lambda p: p.get("bmi", 0) > 40,
        "risk_class": "ObesityRisk",
        "flag": 1,
    },
    {
        "name": "ModerateRisk_HbA1c",
        "description": "Patient with 6.5 <= HbA1c <= 7.0 → ModerateRisk",
        "condition": lambda p: 6.5 <= p.get("hba1c", 0) <= 7.0,
        "risk_class": "ModerateRisk",
        "flag": 0,
    },
]


def infer_from_ontology(patient: Dict[str, Any]) -> Dict[str, Any]:
    """Apply Python-side SWRL-equivalent rules to a patient record.

    Args:
        patient: dict with keys age, bmi, fasting_glucose, hba1c,
                 family_history, hypertension.

    Returns:
        dict with:
            onto_high_risk_flag  (int, 1 = high/obesity risk)
            onto_risk_score      (float in [0, 1])
            onto_risk_class      (str, name of matched rule class)
            onto_rule_fired      (str, name of the fired rule)
            onto_treatments      (list[str], recommended treatment names)
    """
    hba1c = float(patient.get("hba1c", 0))
    age = float(patient.get("age", 0))
    bmi = float(patient.get("bmi", 0))

    # Continuous ontology risk score (mirrors data generation formula)
    onto_risk_score = round(min(max((hba1c - 5.0) / 7.0, 0.0), 1.0), 4)

    # Rule matching
    flag = 0
    risk_class = "LowRisk"
    rule_fired = "NoRule"

    for rule in RULES:
        if rule["condition"]({"hba1c": hba1c, "age": age, "bmi": bmi}):
            flag = rule["flag"]
            risk_class = rule["risk_class"]
            rule_fired = rule["name"]
            break

    # Treatment mapping from ontology individuals
    treatments = _map_treatments(risk_class, hba1c, bmi)

    return {
        "onto_high_risk_flag": flag,
        "onto_risk_score": onto_risk_score,
        "onto_risk_class": risk_class,
        "onto_rule_fired": rule_fired,
        "onto_treatments": treatments,
    }


def _map_treatments(risk_class: str, hba1c: float, bmi: float) -> list[str]:
    """Map ontology risk class → recommended treatment individuals."""
    if risk_class == "HighRisk" and hba1c > 9.0:
        return ["Insulin Therapy", "Metformin"]
    if risk_class == "HighRisk":
        return ["Metformin", "Lifestyle Modification"]
    if risk_class == "ObesityRisk":
        return ["GLP-1 Receptor Agonist", "Lifestyle Modification"]
    if risk_class == "ModerateRisk":
        return ["Lifestyle Modification", "Metformin"]
    return ["Lifestyle Modification"]


def reload_ontology() -> str:
    """Force-reload the OWL file (dynamic update demo).

    Returns:
        Human-readable reload status message.
    """
    onto = load_ontology(force_reload=True)
    if onto is None:
        return "Ontology reload failed (owlready2 unavailable or file missing)."
    classes = list_classes()
    return f"Ontology reloaded successfully. Classes: {', '.join(classes)}"
