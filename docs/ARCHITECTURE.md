# Architecture

```mermaid
flowchart LR
  U["User: English / Hindi / Hinglish"] --> F["Existing web dashboard + chat"]
  F -->|"POST /chat"| I["Interview state"]
  I --> N["Cached symptom normalization"]
  N --> R["Deterministic urgency rules"]
  I --> G["Gemini structured follow-up (optional)"]
  I --> P["Weighted explainable ranking"]
  R --> T["Clinical timeline"]
  P --> T
  T --> F
  T --> PDF["Client-side PDF report"]
  T --> MAP["Maps hospital search"]
```

Safety boundary: Gemini may phrase a follow-up question but cannot override the deterministic emergency rules or create a diagnosis. When Gemini is unavailable, the stateful interview and rule engine remain functional.

## API

| Endpoint | Purpose |
| --- | --- |
| `POST /chat` | Conversational interview; returns a timeline only when sufficient context is collected. |
| `POST /analyze` | Explainable differential and urgency from structured input. |
| `POST /predict` | Compatibility alias for `/analyze`. |
| `POST /urgency` | Deterministic red-flag assessment. |
| `POST /report` / `GET /history` | Demo-mode in-memory report history. |
| `POST /hospitals` | Maps handoff; live Places data needs a provider key. |
| `GET /health` | Readiness and enabled profile count. |
