# AI Interviewer

A Python practice interview application built with FastAPI, Streamlit, SQLite, Groq, PyMuPDF, python-docx, and an isolated Beyond Presence-ready avatar service.

## Features

- Required name and target role profile
- PDF/DOCX resume parsing and summary correction
- Text and video-mode selection
- Beyond Presence managed AI video interview with spoken conversation and transcript-based feedback
- Local camera and Groq speech-to-text/text-to-speech fallback if Beyond Presence is unavailable
- Five role-aware main questions and up to two follow-ups
- Groq structured JSON questions and rubric evaluation
- Mock provider behavior and text fallback without API keys
- Weighted 100-point report with evidence and practice tips
- SQLite session persistence and deletion
- Beyond Presence requires a valid `BEY_API_KEY` with access to an available avatar; the app creates a session-specific interviewer and embeds its managed room
- Account creation and password login, with passwords stored using salted scrypt hashes
- No-account demo access from the landing and login screens

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GROQ_API_KEY` and `BEY_API_KEY` in `.env` or the terminal environment. The backend loads the project `.env` at startup. Groq speech fallback settings (`GROQ_STT_MODEL`, `GROQ_TTS_MODEL`, and `GROQ_TTS_VOICE`) are shown in `.env.example`. Beyond Presence creates an interviewer agent for each video interview; provider plan/usage limits apply.

For deployments where Streamlit and FastAPI run as separate services, set `API_BASE_URL` in the Streamlit service's environment to the publicly reachable FastAPI base URL (for example, `https://your-api-host.example.com`, without a trailing slash). Both login/signup and interview API calls use this setting. The default `http://127.0.0.1:8000` is for local development or the included single-container Docker setup only. Deploy the FastAPI backend as well as the Streamlit frontend; setting this value does not itself host the backend.

## Run

Terminal 1:

```powershell
.\run_backend.ps1
```

Terminal 2:

```powershell
.\run_frontend.ps1
```

Open `http://127.0.0.1:8501`. API documentation is at `http://127.0.0.1:8000/docs`.

## Accounts and demo

New users can create an account with a name, email address, and password of at least eight characters. Email addresses are normalized, duplicate accounts are rejected, and successful signup signs the user in. Account records are stored in the configured SQLite database. Login and signup are available from the landing page; **Try Demo** skips account creation and opens the existing interview workflow.

## Docker

```powershell
docker build -t ai-interviewer .
docker run --env GROQ_API_KEY=$env:GROQ_API_KEY -p 8000:8000 -p 8501:8501 ai-interviewer
```

## Tests

```powershell
pytest
```

## Limitations

This is an approximate practice tool, not a hiring decision system. Groq availability and quotas vary. Beyond Presence access and SDK details must be confirmed by the implementer. The app does not record video or score appearance, accent, emotion, or facial expression.
