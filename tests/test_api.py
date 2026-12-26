from io import BytesIO
from uuid import uuid4

from docx import Document
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _demo_headers() -> dict[str, str]:
    response = client.post("/auth/demo")
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def _signup_headers() -> dict[str, str]:
    email = f"user-{uuid4().hex}@example.test"
    response = client.post(
        "/auth/signup",
        json={"name": "Owner Test", "email": email, "password": "safe-password-123"},
    )
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def _make_docx_bytes(text: str) -> bytes:
    buffer = BytesIO()
    doc = Document()
    doc.add_paragraph(text)
    doc.save(buffer)
    return buffer.getvalue()


def _create_profile_and_resume(headers: dict[str, str], name: str, role: str, resume_text: str):
    profile_resp = client.post("/profiles", json={"name": name, "role": role}, headers=headers)
    assert profile_resp.status_code == 200
    profile = profile_resp.json()
    docx_bytes = _make_docx_bytes(resume_text)
    resume_resp = client.post(
        "/resumes",
        data={"profile_id": str(profile["id"]), "consent": "true"},
        files={"file": ("resume.docx", docx_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        headers=headers,
    )
    assert resume_resp.status_code == 200
    return profile, resume_resp.json(), docx_bytes


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_interview_endpoints_require_authentication():
    assert client.post("/profiles", json={"name": "No Auth", "role": "Developer"}).status_code == 401
    assert client.post("/interviews", json={"profile_id": 1, "resume_id": 1, "mode": "text"}).status_code == 401
    assert client.post("/interviews/1/start").status_code == 401
    assert client.get("/interviews/1/report").status_code == 401
    assert client.delete("/interviews/1").status_code == 401


def test_profile_validation():
    headers = _demo_headers()
    response = client.post("/profiles", json={"name": "", "role": "Developer"}, headers=headers)
    assert response.status_code == 422


def test_cross_user_access_is_denied():
    owner_headers = _signup_headers()
    other_headers = _signup_headers()
    profile, resume, _ = _create_profile_and_resume(
        owner_headers,
        "Owner",
        "Python Developer",
        "Experienced Python FastAPI PostgreSQL developer building scalable APIs.",
    )
    interview = client.post(
        "/interviews",
        json={"profile_id": profile["id"], "resume_id": resume["id"], "mode": "text"},
        headers=owner_headers,
    )
    assert interview.status_code == 200
    interview_id = interview.json()["id"]

    assert client.post(f"/interviews/{interview_id}/start", headers=other_headers).status_code == 403
    assert client.get(f"/resumes/{resume['id']}/file", headers=other_headers).status_code == 403
    assert client.delete(f"/interviews/{interview_id}", headers=other_headers).status_code == 403


def test_resume_file_persists_in_database():
    headers = _demo_headers()
    _, resume, original_bytes = _create_profile_and_resume(
        headers,
        "Resume Owner",
        "Backend Engineer",
        "Built REST APIs with FastAPI, SQLAlchemy, PostgreSQL, and automated pytest suites.",
    )
    download = client.get(f"/resumes/{resume['id']}/file", headers=headers)
    assert download.status_code == 200
    assert download.content == original_bytes
    assert "resume.docx" in download.headers["content-disposition"]


def test_profile_and_interview_flow(monkeypatch):
    async def fake_generate_question(role, resume, history, sequence):
        return {"category": "Role knowledge", "text": f"Test question {sequence}"}

    monkeypatch.setattr("app.main.generate_question", fake_generate_question)
    headers = _demo_headers()
    profile, resume, _ = _create_profile_and_resume(
        headers,
        "Test Student",
        "Python Developer",
        "Python FastAPI SQLAlchemy project experience with REST API design.",
    )
    interview = client.post(
        "/interviews",
        json={"profile_id": profile["id"], "resume_id": resume["id"], "mode": "text"},
        headers=headers,
    )
    assert interview.status_code == 200
    interview_id = interview.json()["id"]
    start = client.post(f"/interviews/{interview_id}/start", headers=headers)
    assert start.status_code == 200


def test_video_voice_endpoints(monkeypatch):
    async def fake_generate_question(role, resume, history, sequence):
        return {"category": "Role knowledge", "text": "Explain how you would design an API."}

    async def fake_transcribe_audio(audio, filename, content_type):
        assert audio == b"fake wav data"
        assert filename == "answer.wav"
        assert content_type == "audio/wav"
        return "I would design a REST API with clear resources."

    async def fake_synthesize_speech(text):
        assert text == "Explain how you would design an API."
        return b"fake mp3 data"

    monkeypatch.setattr("app.main.generate_question", fake_generate_question)
    monkeypatch.setattr("app.main.transcribe_audio", fake_transcribe_audio)
    monkeypatch.setattr("app.main.synthesize_speech", fake_synthesize_speech)

    headers = _demo_headers()
    profile, resume, _ = _create_profile_and_resume(
        headers,
        "Voice Test",
        "Developer",
        "Python API development and distributed backend systems experience.",
    )
    interview = client.post(
        "/interviews",
        json={"profile_id": profile["id"], "resume_id": resume["id"], "mode": "video"},
        headers=headers,
    ).json()

    start = client.post(f"/interviews/{interview['id']}/start", headers=headers)
    assert start.status_code == 200
    transcription = client.post(
        f"/interviews/{interview['id']}/transcribe",
        files={"file": ("answer.wav", b"fake wav data", "audio/wav")},
        headers=headers,
    )
    assert transcription.status_code == 200
    assert transcription.json()["transcript"] == "I would design a REST API with clear resources."

    spoken_question = client.get(f"/interviews/{interview['id']}/question-audio", headers=headers)
    assert spoken_question.status_code == 200
    assert spoken_question.headers["content-type"] == "audio/mpeg"
    assert spoken_question.content == b"fake mp3 data"


def test_beyond_presence_video_report(monkeypatch):
    async def fake_create_interview_agent(interview_id, role, resume_summary):
        assert role == "Developer"
        assert "Python" in resume_summary
        return {"agent_id": "test-agent-id", "url": "https://bey.chat/test-agent-id", "name": "Test interviewer"}

    async def fake_fetch_agent_transcript(agent_id):
        assert agent_id == "test-agent-id"
        return [
            {"sender": "ai", "message": "Tell me about your Python experience."},
            {"sender": "user", "message": "I built a FastAPI project."},
        ]

    async def fake_evaluate_answers(role, resume, qa_pairs):
        assert qa_pairs[0]["answer"] == "I built a FastAPI project."
        scores = {"technical_or_role_knowledge": 8.0, "relevance_and_completeness": 7.0, "problem_solving_reasoning": 7.0, "clarity_and_structure": 8.0}
        from app.services.llm import calculate_overall
        return {"category_scores": scores, "overall_score": calculate_overall(scores), "feedback": {"strengths": [], "gaps": [], "practice_tips": [], "evidence": [], "incomplete_session": True}}

    monkeypatch.setattr("app.main.create_interview_agent", fake_create_interview_agent)
    monkeypatch.setattr("app.main.fetch_agent_transcript", fake_fetch_agent_transcript)
    monkeypatch.setattr("app.main.evaluate_answers", fake_evaluate_answers)

    headers = _demo_headers()
    profile, resume, _ = _create_profile_and_resume(
        headers,
        "Avatar Test",
        "Developer",
        "Python FastAPI project experience building AI-powered web services.",
    )
    interview = client.post(
        "/interviews",
        json={"profile_id": profile["id"], "resume_id": resume["id"], "mode": "video"},
        headers=headers,
    ).json()

    avatar = client.post(f"/interviews/{interview['id']}/avatar", headers=headers)
    assert avatar.status_code == 200
    assert avatar.json()["url"] == "https://bey.chat/test-agent-id"

    report = client.post(f"/interviews/{interview['id']}/finish", headers=headers)
    assert report.status_code == 200
    assert report.json()["overall_score"] > 0
