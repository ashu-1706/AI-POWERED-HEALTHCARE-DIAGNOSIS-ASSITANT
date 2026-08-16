"""Gemini augmentation. The deterministic interview/prediction path remains the safe fallback."""
import os
import json
import logging
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

def chat_with_gemini(message: str, history: list[dict[str, str]]) -> str | None:
    key = os.getenv("GEMINI_API_KEY")
    if not key: return None
    prompt = """You are Bharat Health AI. Write one short follow-up question in the user's language (English, Hindi, or Hinglish). Do not diagnose, prescribe, or give dosing. Escalate chest pain, breathing difficulty, unconsciousness, seizures, blood vomiting, or stroke signs to 108/112. Context: """
    try:
        client = genai.Client(api_key=key)
        response = client.models.generate_content(model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), contents=f"{prompt}\nHistory: {history}\nUser: {message}")
        return response.text
    except Exception as error:
        logger.warning("Gemini follow-up unavailable; using deterministic interview: %s", type(error).__name__)
        return None

def structured_followup(message: str, history: list[dict[str, str]]) -> dict | None:
    """Request strictly shaped triage metadata; deterministic code remains source of urgency."""
    key = os.getenv("GEMINI_API_KEY")
    if not key: return None
    schema = {"type":"object","properties":{"next_question":{"type":"string"},"summary":{"type":"string"},"severity":{"type":"string"}},"required":["next_question","summary","severity"]}
    prompt = "Return JSON only. You are an informational triage assistant. Ask one relevant follow-up question in the user's language. Never diagnose, prescribe, or override emergency rules."
    try:
        client = genai.Client(api_key=key)
        response = client.models.generate_content(model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), contents=f"{prompt}\nHistory: {history}\nUser: {message}", config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=schema))
        data = json.loads(response.text)
        required = ("next_question", "summary", "severity")
        if not isinstance(data, dict) or not all(isinstance(data.get(key), str) and data[key].strip() for key in required):
            raise ValueError("Gemini returned an invalid structured response")
        return data
    except Exception as error:
        logger.warning("Gemini structured response unavailable; using deterministic interview: %s", type(error).__name__)
        return None
