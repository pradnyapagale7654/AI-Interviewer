import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _get_setting(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value is not None and value != "":
        return value
    try:
        import streamlit as st

        secret_value = st.secrets.get(name)
        if secret_value is not None and str(secret_value) != "":
            return str(secret_value)
    except Exception:
        pass
    return default


def _parse_origins(raw: str) -> list[str]:
    origins = [item.strip().rstrip("/") for item in raw.split(",") if item.strip()]
    return origins or ["http://localhost:8501"]


DATABASE_URL = _get_setting("DATABASE_URL", f"sqlite:///{BASE_DIR / 'ai_interviewer.db'}")
API_BASE_URL = _get_setting("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
CORS_ORIGINS = _parse_origins(_get_setting("CORS_ORIGINS", "http://localhost:8501"))
SESSION_SECRET = _get_setting("SESSION_SECRET", "")
SESSION_TOKEN_TTL_HOURS = int(_get_setting("SESSION_TOKEN_TTL_HOURS", "24"))
GROQ_API_KEY = _get_setting("GROQ_API_KEY", "")
GROQ_MODEL = _get_setting("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_STT_MODEL = _get_setting("GROQ_STT_MODEL", "whisper-large-v3-turbo")
GROQ_TTS_MODEL = _get_setting("GROQ_TTS_MODEL", "playai-tts")
GROQ_TTS_VOICE = _get_setting("GROQ_TTS_VOICE", "Fritz-PlayAI")
BEY_API_KEY = _get_setting("BEY_API_KEY", _get_setting("BEYOND_PRESENCE_API_KEY", ""))
BEYOND_PRESENCE_API_KEY = BEY_API_KEY
MAX_UPLOAD_MB = int(_get_setting("MAX_UPLOAD_MB", "10"))
MAX_QUESTIONS = int(_get_setting("MAX_QUESTIONS", "5"))
MAX_FOLLOWUPS = int(_get_setting("MAX_FOLLOWUPS", "2"))
LLM_TIMEOUT_SECONDS = int(_get_setting("LLM_TIMEOUT_SECONDS", "30"))
LLM_MAX_RETRIES = int(_get_setting("LLM_MAX_RETRIES", "2"))
