# Bharat Health AI

An India-first, Hinglish-aware symptom analysis assistant evolved from the original Disease Prediction System. It keeps the existing 42-condition encyclopedia and weighted symptom rules, then adds a startup-style dashboard, top-five possible conditions, urgency guidance, voice input, local report history, PDF export, hospital search and an optional Gemini follow-up assistant.

> **Medical disclaimer:** This application provides informational suggestions only and is **NOT** a medical diagnosis. Please consult a qualified healthcare professional. For chest pain, difficulty breathing, unconsciousness, seizures, blood vomiting or stroke signs, call **108** or **112** immediately.

## Structure

```text
.
├── index.html                 # Existing disease library and application shell
├── sbdps-enhancements.js      # Existing Hinglish aliases, chat and rule predictor
├── bharat-health-features.js  # Dashboard, urgency, reports, voice, PDF and maps
├── backend/
│   ├── main.py                # FastAPI endpoints and application wiring
│   ├── prediction.py          # Weighted, explainable differential ranking
│   ├── interview.py           # Follow-up interview state machine
│   ├── urgency.py             # Deterministic red-flag triage
│   ├── gemini.py              # Optional Gemini follow-up augmentation
│   ├── hospital.py             # Maps-provider boundary
│   ├── report.py               # In-memory report history (demo)
│   ├── models.py              # Pydantic request/response contracts
│   └── utils.py               # Hinglish normalization and caching
│   └── requirements.txt
└── .env.example
```

## Run locally

### Fast demo (no API keys)

Open the project with any local static server, for example VS Code Live Server. The rule-based analyzer, Hinglish support, urgency detector, voice input (Chrome), PDF export, Maps search, and private browser history work without keys.

### Gemini follow-up chat

1. Copy `.env.example` to `backend/.env` and set `GEMINI_API_KEY`.
2. From the project root, run:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r backend\requirements.txt
   $env:GEMINI_API_KEY="your_key"
   uvicorn backend.main:app --reload --port 8000
   ```

3. Serve `index.html` at `http://localhost:5500`. The chat automatically uses Gemini when the API is available and otherwise retains its safe local fallback.

## Required keys

- `GEMINI_API_KEY` — enables server-side Gemini follow-up questions.
- Firebase Web credentials — needed to replace local-only history with Google/email sign-in and synced reports.
- Google Maps JavaScript API key — needed only for an embedded branded map. The current demo uses a privacy-friendly Google Maps search link and needs no key.

## Hackathon demo flow

1. Enter “Mujhe 2 din se bukhar aur khansi hai” or use the microphone.
2. Show top-five possible conditions, symptom explanation, urgency and specialist cue.
3. Ask a follow-up in the AI assistant.
4. Save and download the health report.
5. Click Nearby hospitals and show location-aware directions.
6. Demonstrate the emergency path with “seene me dard”.

## API smoke tests

With the API running, open `http://127.0.0.1:8000/docs` for the interactive API documentation. Send `POST /chat` with `{"session_id":"demo-1","message":"Mujhe bukhar hai"}` and continue with the same session ID. The API collects interview context before returning an `analysis.timeline` with symptoms, urgency, clinician suggestion, reasoning, and general next steps.

**Medical disclaimer:** This application provides informational guidance only and is not a substitute for professional medical advice, diagnosis, or treatment. If you experience severe symptoms or a medical emergency, contact your local emergency services or seek immediate medical care.

## Deployment

- Deploy static files to Firebase Hosting, Netlify, or Vercel.
- Deploy `backend/` to Cloud Run, Render, or Railway; set `GEMINI_API_KEY` and `ALLOWED_ORIGINS` as platform secrets.
- Use HTTPS in production: microphone access and location requests require it.
- Do not put Gemini, Firebase admin, or unrestricted Maps keys in frontend code.

## Future scope

- Firebase Authentication with Google and email login, plus Firestore-synced encrypted reports.
- Embedded Google Maps with ratings, distance, open-now status and hospital filters.
- Validated clinical dataset/model service with clinical review and evaluation.
- Regional language speech recognition, accessibility modes, consent controls and anonymized public-health insights.
