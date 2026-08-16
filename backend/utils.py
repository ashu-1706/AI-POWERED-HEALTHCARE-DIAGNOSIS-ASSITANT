import re
from functools import lru_cache

ALIASES = {
    "bukhar": "fever", "tez bukhar": "high fever", "khansi": "cough", "sukhi khansi": "dry cough",
    "balgam": "mucus", "sir dard": "headache", "sar dard": "headache", "pet dard": "abdominal pain",
    "pet me dard": "abdominal pain", "ulti": "vomiting", "matli": "nausea", "thakan": "fatigue",
    "kamzori": "fatigue", "kamjori": "fatigue", "saans phoolna": "shortness of breath",
    "saans lene mein dikkat": "difficulty breathing", "seene me dard": "chest pain",
    "chhati me dard": "chest pain", "jodo ka dard": "joint pain", "badan dard": "body pain",
    "gala dard": "sore throat", "naak behna": "runny nose", "chakkar": "dizziness",
    "behoshi": "loss of consciousness", "daura": "seizure", "khoon ki ulti": "blood vomiting",
}

@lru_cache(maxsize=1024)
def normalize_text(text: str) -> str:
    output = f" {text.lower().strip()} "
    for source, target in sorted(ALIASES.items(), key=lambda pair: len(pair[0]), reverse=True):
        output = output.replace(source, target)
    return re.sub(r"\s+", " ", output).strip()

def extract_symptoms(text: str, vocabulary: set[str]) -> list[str]:
    normalized = normalize_text(text)
    return sorted([item for item in vocabulary if item in normalized], key=len, reverse=True)
