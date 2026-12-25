import re
from pathlib import PurePath
import fitz
from docx import Document

ALLOWED_EXTENSIONS = {".pdf", ".docx"}

def sanitize_filename(filename: str) -> str:
    name = PurePath(filename).name
    return re.sub(r"[^A-Za-z0-9._-]", "_", name)

def extract_resume(path: str) -> str:
    suffix = PurePath(path).suffix.lower()
    if suffix == ".pdf":
        text_parts = []
        with fitz.open(path) as pdf:
            for page in pdf:
                text_parts.append(page.get_text("text") or "")
        text = "\n".join(text_parts).strip()
    elif suffix == ".docx":
        document = Document(path)
        text = "\n".join(p.text for p in document.paragraphs).strip()
    else:
        raise ValueError("Unsupported file type")
    if len(text) < 20:
        raise ValueError("The resume appears unreadable or contains only scanned text")
    return text[:15000]
