from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_profile_validation():
    response = client.post("/profiles", json={"name": "", "role": "Developer"})
    assert response.status_code == 422

def test_profile_and_interview_flow(monkeypatch):
    async def fake_generate_question(role, resume, history, sequence):
        return {"category": "Role knowledge", "text": f"Test question {sequence}"}

    monkeypatch.setattr("app.main.generate_question", fake_generate_question)
    profile = client.post("/profiles", json={"name": "Test Student", "role": "Python Developer"})
    assert profile.status_code == 200
    profile_id = profile.json()["id"]
    from app.database import SessionLocal
    from app import models
    db = SessionLocal()
    resume = models.Resume(profile_id=profile_id, extracted_text="Python FastAPI SQLAlchemy project experience", corrected_summary="Python, FastAPI, SQLAlchemy")
    db.add(resume)
    db.commit()
    db.refresh(resume)
    interview = client.post("/interviews", json={"profile_id": profile_id, "resume_id": resume.id, "mode": "text"})
    assert interview.status_code == 200
    interview_id = interview.json()["id"]
    start = client.post(f"/interviews/{interview_id}/start")
    assert start.status_code == 200
    db.close()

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

    profile = client.post("/profiles", json={"name": "Voice Test", "role": "Developer"}).json()
    from app.database import SessionLocal
    from app import models
    db = SessionLocal()
    resume = models.Resume(profile_id=profile["id"], extracted_text="Python API development", corrected_summary="Python API development")
    db.add(resume)
    db.commit()
    db.refresh(resume)
    interview = client.post("/interviews", json={"profile_id": profile["id"], "resume_id": resume.id, "mode": "video"}).json()
    db.close()

    start = client.post(f"/interviews/{interview['id']}/start")
    assert start.status_code == 200
    transcription = client.post(
        f"/interviews/{interview['id']}/transcribe",
        files={"file": ("answer.wav", b"fake wav data", "audio/wav")},
    )
    assert transcription.status_code == 200
    assert transcription.json()["transcript"] == "I would design a REST API with clear resources."

    spoken_question = client.get(f"/interviews/{interview['id']}/question-audio")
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

    profile = client.post("/profiles", json={"name": "Avatar Test", "role": "Developer"}).json()
    from app.database import SessionLocal
    from app import models
    db = SessionLocal()
    resume = models.Resume(profile_id=profile["id"], extracted_text="Python FastAPI", corrected_summary="Python FastAPI")
    db.add(resume)
    db.commit()
    db.refresh(resume)
    interview = client.post("/interviews", json={"profile_id": profile["id"], "resume_id": resume.id, "mode": "video"}).json()
    db.close()

    avatar = client.post(f"/interviews/{interview['id']}/avatar")
    assert avatar.status_code == 200
    assert avatar.json()["url"] == "https://bey.chat/test-agent-id"

    report = client.post(f"/interviews/{interview['id']}/finish")
    assert report.status_code == 200
    assert report.json()["overall_score"] > 0
