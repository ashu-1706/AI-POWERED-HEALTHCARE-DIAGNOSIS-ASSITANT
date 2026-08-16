"""Bharat Health AI API — modular, explainable decision-support service."""
import logging
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from .gemini import chat_with_gemini, structured_followup
from .hospital import nearby_hospitals
from .interview import receive
from .models import AnalyzeRequest, AnalyzeResponse, ChatRequest, ChatResponse, ClinicalTimeline, ReportRequest
from .prediction import catalog_count, predict
from .report import HISTORY, save
from .urgency import assess_urgency

load_dotenv()
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)
DISCLAIMER = "This application provides informational suggestions only and is not a substitute for professional medical advice."

app = FastAPI(title="Bharat Health AI API", version="2.0.0")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500").split(","), allow_methods=["*"], allow_headers=["*"])

def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    symptoms, predictions = predict(request.text, request.context)
    urgency = assess_urgency(request.text, request.context)
    tips = ["Rest, hydrate and note when symptoms started.", "Avoid self-medicating with antibiotics."]
    if urgency.level == "low": tips.append("Seek medical advice if symptoms persist beyond 2–3 days or worsen.")
    top = predictions[0] if predictions else None
    timeline = ClinicalTimeline(
        symptoms=symptoms,
        duration=f"{request.context.duration_days} day(s)" if request.context.duration_days is not None else "Not provided",
        severity=urgency.level,
        red_flags=urgency.red_flags,
        recommended_specialist=top.specialist if top else "General Physician",
        self_care=tips,
        doctor_visit=urgency.message,
        reasoning=top.rationale if top else "More symptom details are needed before listing possible conditions.",
    )
    return AnalyzeResponse(normalized_symptoms=symptoms, predictions=predictions, urgency=urgency, health_tips=tips, timeline=timeline)

@app.get("/health")
def health():
    return {"status": "ok", "disease_catalog_target": catalog_count(), "disclaimer": DISCLAIMER}

@app.post("/analyze", response_model=AnalyzeResponse)
@app.post("/predict", response_model=AnalyzeResponse)
def analyze_endpoint(payload: AnalyzeRequest):
    return analyze(payload)

@app.post("/urgency")
def urgency_endpoint(payload: AnalyzeRequest):
    return assess_urgency(payload.text, payload.context)

@app.post("/chat", response_model=ChatResponse)
@app.post("/api/chat", response_model=ChatResponse)  # backward compatibility with current frontend
def chat(payload: ChatRequest):
    state = receive(payload.session_id, payload.message)
    context = state.context()
    early = assess_urgency(state.symptoms_text + " " + payload.message, context)
    if early.level == "emergency":
        response = analyze(AnalyzeRequest(text=state.symptoms_text, context=context))
        return ChatResponse(reply=early.message + " " + DISCLAIMER, session_id=payload.session_id, ready_for_analysis=True, analysis=response)
    question = state.next_question()
    if question:
        structured = structured_followup(payload.message, state.turns)
        gemini_reply = (structured or {}).get("next_question") or chat_with_gemini(payload.message, state.turns)
        return ChatResponse(reply=gemini_reply or question, session_id=payload.session_id, ready_for_analysis=False)
    response = analyze(AnalyzeRequest(text=state.symptoms_text + " " + " ".join(state.answers.values()), context=context))
    return ChatResponse(reply="Thank you. Here is an informational symptom summary and possible next steps. " + DISCLAIMER, session_id=payload.session_id, ready_for_analysis=True, analysis=response)

@app.post("/report")
def report_endpoint(payload: ReportRequest):
    item = save(payload.analysis, payload.conversation_summary)
    return {"report": item, "disclaimer": DISCLAIMER}

@app.get("/history")
def history_endpoint(limit: int = 10):
    return {"reports": HISTORY[:max(1, min(limit, 100))]}

@app.post("/hospitals")
def hospital_endpoint(payload: AnalyzeRequest, latitude: float | None = None, longitude: float | None = None):
    return nearby_hospitals(latitude, longitude, assess_urgency(payload.text, payload.context))
