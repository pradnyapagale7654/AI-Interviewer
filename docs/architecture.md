# Architecture

The Streamlit interface calls a FastAPI REST API. FastAPI validates requests, stores SQLite records, parses PDF/DOCX resumes, and calls Groq for structured question and evaluation JSON. Video mode creates a session-specific Beyond Presence Managed Agent through its REST API and embeds the provider's managed call. At call completion, the app retrieves the provider transcript and evaluates the text answers. A local camera plus Groq text-to-speech/speech-to-text mode is available as a fallback.

- Resume and answer text are external-provider candidates only with consent.
- The text transcript is the scoring source; recorded answers are transcribed before submission.
- Video is never recorded or used for appearance, accent, or emotion scoring.
- The Beyond Presence call sends live media to the provider; the local fallback does not persist camera frames and evaluates only transcript text.
- API keys are server environment variables.
- SQLite is used locally; PostgreSQL can replace it through `DATABASE_URL`.
