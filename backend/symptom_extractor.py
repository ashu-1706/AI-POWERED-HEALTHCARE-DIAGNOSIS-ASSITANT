"""Explicit symptom-extraction boundary, reusable by chat and analysis routes."""
from functools import lru_cache
from .prediction import vocabulary
from .utils import extract_symptoms, normalize_text

@lru_cache(maxsize=1024)
def extract(text: str) -> list[str]:
    return extract_symptoms(normalize_text(text), vocabulary())
