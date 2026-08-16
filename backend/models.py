"""Typed API contracts for Bharat Health AI."""
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

UrgencyLevel = Literal["low", "medium", "high", "emergency"]

class PatientContext(BaseModel):
    age: int | None = Field(default=None, ge=0, le=120)
    duration_days: int | None = Field(default=None, ge=0, le=3650)
    temperature_f: float | None = Field(default=None, ge=90, le=115)
    risk_factors: list[str] = Field(default_factory=list)
    answers: dict[str, str | bool | int | float] = Field(default_factory=dict)

class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    context: PatientContext = Field(default_factory=PatientContext)
    session_id: str | None = None

class DiseaseResult(BaseModel):
    name: str
    category: str
    confidence: int
    matched_symptoms: list[str]
    missing_supporting_symptoms: list[str]
    specialist: str
    rationale: str

class UrgencyResult(BaseModel):
    level: UrgencyLevel
    message: str
    red_flags: list[str] = Field(default_factory=list)

class ClinicalTimeline(BaseModel):
    """Frontend-ready summary; wording is informational and never diagnostic."""
    symptoms: list[str]
    duration: str = "Not provided"
    severity: str
    red_flags: list[str] = Field(default_factory=list)
    recommended_specialist: str = "General Physician"
    self_care: list[str] = Field(default_factory=list)
    doctor_visit: str
    reasoning: str

class AnalyzeResponse(BaseModel):
    normalized_symptoms: list[str]
    predictions: list[DiseaseResult]
    urgency: UrgencyResult
    health_tips: list[str]
    next_question: str | None = None
    timeline: ClinicalTimeline | None = None

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str = "default"
    context: PatientContext = Field(default_factory=PatientContext)

class ChatResponse(BaseModel):
    reply: str
    session_id: str
    ready_for_analysis: bool
    analysis: AnalyzeResponse | None = None

class ReportRequest(BaseModel):
    analysis: AnalyzeResponse
    conversation_summary: str = ""
    hospital: str | None = None
    patient_name: str | None = None

class HistoryItem(BaseModel):
    id: str
    created_at: datetime
    summary: str
    analysis: AnalyzeResponse
