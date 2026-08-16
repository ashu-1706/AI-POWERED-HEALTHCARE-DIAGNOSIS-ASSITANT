from .models import PatientContext, UrgencyResult
from .utils import normalize_text

EMERGENCY = {"chest pain", "difficulty breathing", "loss of consciousness", "blood vomiting", "seizure", "facial drooping", "slurred speech"}
HIGH = {"shortness of breath", "persistent vomiting", "high fever", "severe abdominal pain"}

def assess_urgency(text: str, context: PatientContext) -> UrgencyResult:
    symptoms = {item for item in EMERGENCY | HIGH if item in normalize_text(text)}
    if symptoms & EMERGENCY:
        return UrgencyResult(level="emergency", red_flags=sorted(symptoms & EMERGENCY), message="Possible emergency warning signs. Call Ambulance 108 or Emergency 112 now; do not wait for an online assessment.")
    if (context.temperature_f and context.temperature_f >= 103) or symptoms & HIGH:
        return UrgencyResult(level="high", red_flags=sorted(symptoms & HIGH), message="Same-day in-person medical assessment is recommended, especially if symptoms worsen.")
    if any(term in normalize_text(text) for term in ("fever", "persistent cough", "body pain", "abdominal pain")):
        return UrgencyResult(level="medium", message="Arrange a doctor consultation within 24 hours if symptoms persist, recur, or worsen.")
    return UrgencyResult(level="low", message="Home care and monitoring may be reasonable for mild symptoms. Seek care if you are worried or new symptoms appear.")
