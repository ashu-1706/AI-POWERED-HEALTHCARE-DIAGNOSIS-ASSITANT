"""Small state machine that prevents premature disease output."""
from dataclasses import dataclass, field
from .models import PatientContext
from .utils import normalize_text

QUESTIONS = (
    ("duration_days", "How many days have you had these symptoms?"),
    ("temperature_f", "What is the highest temperature, if you measured it? (°F or °C)"),
    ("cough_type", "Is the cough dry, or is there mucus/phlegm?"),
    ("breathing", "Do you have difficulty breathing, chest pain, or bluish lips?"),
    ("risk", "Any major medical conditions, pregnancy, or medicines you take regularly?"),
)

@dataclass
class InterviewState:
    symptoms_text: str = ""
    answers: dict[str, str] = field(default_factory=dict)
    turns: list[dict[str, str]] = field(default_factory=list)

    def update(self, message: str) -> None:
        self.turns.append({"role": "user", "content": message})
        if not self.symptoms_text:
            self.symptoms_text = message
        elif len(self.answers) < len(QUESTIONS):
            self.answers[QUESTIONS[len(self.answers)][0]] = message

    def next_question(self) -> str | None:
        if len(self.answers) >= 4:
            return None
        return QUESTIONS[len(self.answers)][1]

    def context(self) -> PatientContext:
        ctx = PatientContext(answers=self.answers)
        duration = self.answers.get("duration_days", "")
        if duration.isdigit(): ctx.duration_days = int(duration)
        temp = self.answers.get("temperature_f", "").lower().replace("°", "").replace("f", "").strip()
        try:
            value = float(temp)
            ctx.temperature_f = value * 9 / 5 + 32 if "c" in self.answers.get("temperature_f", "").lower() else value
        except ValueError: pass
        return ctx

SESSIONS: dict[str, InterviewState] = {}

def receive(session_id: str, message: str) -> InterviewState:
    state = SESSIONS.setdefault(session_id, InterviewState())
    state.update(normalize_text(message))
    return state
