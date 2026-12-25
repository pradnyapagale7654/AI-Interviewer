# Privacy and retention

- A resume upload requires explicit consent.
- Configure `GROQ_API_KEY` only on the server.
- The application sends the role, corrected resume summary, and interview answers to Groq for questions and evaluation.
- Beyond Presence video interviews send the resume summary and live audio/video conversation to that provider; the app fetches the provider's transcript for its report. Check the provider's retention terms before use.
- If Beyond Presence is unavailable, the local video fallback previews camera video without saving it and sends recorded answer audio to Groq for transcription. Transcripts, not appearance, are scored.
- The prototype stores local SQLite records and uploaded files until the session is deleted.
- Use synthetic resumes for demonstrations.
- Delete the interview from the report screen or use `DELETE /interviews/{id}`.
- Do not store API keys in source code or logs.
