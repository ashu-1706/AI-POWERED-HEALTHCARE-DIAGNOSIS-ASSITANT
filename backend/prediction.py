"""Explainable, deterministic differential ranking. This is decision support, not diagnosis."""
from dataclasses import dataclass
from functools import lru_cache
from .models import DiseaseResult, PatientContext
from .utils import extract_symptoms, normalize_text

@dataclass(frozen=True)
class DiseaseProfile:
    name: str
    category: str
    specialist: str
    required: dict[str, int]
    optional: dict[str, int]
    risk: tuple[str, ...] = ()
    age_min: int | None = None
    age_max: int | None = None

CORE: tuple[DiseaseProfile, ...] = (
    DiseaseProfile("Influenza", "Respiratory", "General Physician", {"fever": 35, "dry cough": 25}, {"fatigue":15,"headache":10,"body pain":20,"sore throat":10,"runny nose":8}),
    DiseaseProfile("Viral Fever", "Common", "General Physician", {"fever": 40}, {"fatigue":18,"body pain":18,"headache":14,"sore throat":10,"runny nose":8}),
    DiseaseProfile("COVID-19", "Respiratory", "General Physician", {"fever":25,"dry cough":25}, {"fatigue":18,"loss of smell":24,"sore throat":10,"shortness of breath":20,"body pain":10}),
    DiseaseProfile("Common Cold", "Respiratory", "General Physician", {"runny nose":30}, {"sneezing":25,"sore throat":20,"cough":18,"headache":8,"fever":8}),
    DiseaseProfile("Acute Bronchitis", "Respiratory", "Pulmonologist", {"cough":35}, {"mucus":20,"sore throat":10,"fatigue":12,"fever":10,"shortness of breath":12}),
    DiseaseProfile("Pneumonia", "Respiratory", "Pulmonologist", {"cough":25,"fever":22}, {"mucus":18,"chills":16,"shortness of breath":25,"chest pain":18,"fatigue":10}),
    DiseaseProfile("Dengue Fever", "Infectious", "General Physician", {"fever":32,"headache":18}, {"joint pain":20,"body pain":18,"rash":18,"vomiting":12,"fatigue":12}),
    DiseaseProfile("Malaria", "Infectious", "General Physician", {"fever":30,"chills":25}, {"sweating":18,"headache":12,"body pain":12,"vomiting":10,"fatigue":10}),
    DiseaseProfile("Typhoid Fever", "Digestive", "Gastroenterologist", {"fever":28,"abdominal pain":24}, {"fatigue":14,"headache":10,"vomiting":12,"diarrhea":10,"constipation":8}),
    DiseaseProfile("Gastroenteritis", "Digestive", "Gastroenterologist", {"diarrhea":30,"vomiting":20}, {"abdominal pain":20,"nausea":14,"fever":10,"fatigue":8}),
    DiseaseProfile("Food Poisoning", "Digestive", "Gastroenterologist", {"vomiting":25,"diarrhea":25}, {"abdominal pain":25,"nausea":18,"fever":8}),
    DiseaseProfile("Migraine", "Neurology", "Neurologist", {"headache":35}, {"nausea":18,"vomiting":14,"dizziness":12,"sensitivity to light":18}),
    DiseaseProfile("Asthma Exacerbation", "Respiratory", "Pulmonologist", {"shortness of breath":30,"wheezing":28}, {"cough":18,"chest tightness":20}, risk=("asthma",)),
    DiseaseProfile("Acid Reflux (GERD)", "Digestive", "Gastroenterologist", {"heartburn":35}, {"abdominal pain":12,"nausea":10,"chest pain":12,"cough":8}),
    DiseaseProfile("Urinary Tract Infection", "Common", "General Physician", {"burning urination":35}, {"frequent urination":25,"lower abdominal pain":20,"fever":10}),
    DiseaseProfile("Hypertension", "Heart", "Cardiologist", {"high blood pressure":35}, {"headache":12,"dizziness":12,"chest pain":15,"shortness of breath":12}, risk=("hypertension",)),
    DiseaseProfile("Acute Coronary Syndrome", "Heart", "Cardiologist", {"chest pain":35}, {"shortness of breath":20,"sweating":16,"arm pain":18,"jaw pain":18,"nausea":10}),
    DiseaseProfile("Stroke", "Emergency", "Neurologist", {"facial drooping":35,"slurred speech":35}, {"weakness":22,"dizziness":10,"loss of consciousness":15}),
)

@lru_cache(maxsize=1)
def vocabulary() -> set[str]:
    return {symptom for profile in CORE for symptom in (*profile.required, *profile.optional)} | {"high fever", "persistent vomiting", "blood vomiting", "seizure", "loss of consciousness", "difficulty breathing"}

def _score(profile: DiseaseProfile, found: set[str], context: PatientContext) -> DiseaseResult | None:
    matched_required = [(s,w) for s,w in profile.required.items() if s in found]
    matched_optional = [(s,w) for s,w in profile.optional.items() if s in found]
    # Do not surface a condition solely due to a weak, nonspecific optional symptom.
    if not matched_required:
        return None
    raw = sum(w for _,w in matched_required) + sum(w for _,w in matched_optional)
    denominator = sum(profile.required.values()) + sum(profile.optional.values())
    coverage = raw / denominator
    required_coverage = len(matched_required) / len(profile.required)
    confidence = round(min(96, 18 + 52 * coverage + 24 * required_coverage))
    if context.age is not None:
        if profile.age_min is not None and context.age < profile.age_min: confidence = max(1, confidence - 15)
        if profile.age_max is not None and context.age > profile.age_max: confidence = max(1, confidence - 15)
    if set(context.risk_factors) & set(profile.risk): confidence = min(96, confidence + 6)
    matched = [s for s,_ in matched_required + matched_optional]
    missing = [s for s in (*profile.required, *profile.optional) if s not in found][:3]
    return DiseaseResult(name=profile.name, category=profile.category, confidence=confidence, matched_symptoms=matched, missing_supporting_symptoms=missing, specialist=profile.specialist, rationale=f"Matched {', '.join(matched)}. Confidence reflects weighted symptom coverage, not a confirmed diagnosis.")

def predict(text: str, context: PatientContext, limit: int = 5) -> tuple[list[str], list[DiseaseResult]]:
    found = set(extract_symptoms(normalize_text(text), vocabulary()))
    # A single nonspecific symptom (for example, fever alone) is not enough evidence
    # to present a differential diagnosis. The interview should gather more context.
    if len(found) < 2:
        return sorted(found), []
    results = [_score(profile, found, context) for profile in CORE]
    ranked = sorted((item for item in results if item), key=lambda item: item.confidence, reverse=True)
    return sorted(found), ranked[:limit]

def catalog_count() -> int:
    """Number of clinically explainable profiles currently enabled for ranking."""
    return len(CORE)
