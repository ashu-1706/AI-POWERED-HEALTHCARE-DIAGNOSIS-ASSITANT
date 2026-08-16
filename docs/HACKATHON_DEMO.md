# Presentation Notes & Demo Script

## Judge opening line

“Bharat Health AI helps an Indian user describe symptoms naturally in Hinglish, then collects only the missing context before giving an explainable, safety-first next step.”

## Two-minute demo

1. Enter `Mujhe bukhar hai` in chat. Show that the system asks follow-up questions rather than guessing.
2. Answer duration, temperature, cough type and breathing question. Show the clinical timeline with matched and missing evidence.
3. Enter `seene me dard` in a new consultation. Highlight immediate 108/112 escalation.
4. Save the report, download the PDF, then open nearby hospitals.
5. Disable the Gemini key or stop the API to demonstrate the local fallback message.

## Innovation cues

- Hinglish symptom normalization for Indian users.
- Conversational information collection instead of a one-shot diagnosis claim.
- Explainability and deterministic red-flag safety layer around optional generative AI.
- A practical handoff: clinician recommendation, report, and Maps search.

## Future scope

- Clinically governed dataset and prospective validation before any clinical deployment.
- Authenticated, encrypted report storage with user consent and retention controls.
- Live Google Places results and multilingual accessibility testing.
