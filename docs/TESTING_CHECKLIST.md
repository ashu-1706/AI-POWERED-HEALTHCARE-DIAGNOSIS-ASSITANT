# Testing Checklist

- [ ] Start API with and without `GEMINI_API_KEY`.
- [ ] Chat: Hinglish fever flow asks context before showing conditions.
- [ ] Chat: reuse one session ID; start a new session ID for a new consultation.
- [ ] Emergency: chest pain, blood vomiting, seizure, breathing difficulty and stroke signs return emergency guidance.
- [ ] Invalid / empty API body returns FastAPI validation errors.
- [ ] Disconnect network: chat displays the offline informational fallback.
- [ ] Browser: microphone unavailable shows a clear supported-browser message.
- [ ] Browser: deny location access; nearby-hospital search still opens.
- [ ] PDF report downloads and includes disclaimer.
- [ ] Mobile: chat, dashboard and library remain readable at 360 px width.
- [ ] Verify no real API key appears in static HTML or JavaScript.
