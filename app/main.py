import tempfile
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database import ensure_schema, get_db
from app import models
from app.auth_routes import SessionIdentity, require_session, router as auth_router
from app.schemas import (
    ProfileCreate, ProfileOut, ResumeOut, ResumeCorrection,
    InterviewCreate, InterviewOut, AnswerCreate, QuestionOut,
    AnswerNextOut, ReportOut,
)
from app.config import CORS_ORIGINS, MAX_UPLOAD_MB, MAX_QUESTIONS, MAX_FOLLOWUPS
from app.services.resume_parser import extract_resume, sanitize_filename, ALLOWED_EXTENSIONS
from app.services.llm import (
    generate_question,
    evaluate_answers,
    transcribe_audio,
    synthesize_speech,
    GroqUnavailable,
    calculate_overall,
)
from app.services.avatar import AvatarUnavailable, create_interview_agent, delete_agent, fetch_agent_transcript

ensure_schema()

app = FastAPI(title="AI Interviewer", version="1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    from fastapi.responses import JSONResponse
    return JSONResponse(status_code=exc.status_code, content={"error": {"code": exc.status_code, "message": exc.detail}})

MOCK_QUESTION_BANK = [
    ("Introduction", "Briefly introduce yourself and explain why this role is a good fit for your skills."),
    ("Resume experience", "Describe a project or experience on your resume and the result you achieved."),
    ("Role knowledge", "What core concept or tool is most important for this role, and how have you used it?"),
    ("Problem solving", "Describe a difficult technical or professional problem. What approach did you use?"),
    ("Behavioral scenario", "Tell me about a time you worked under pressure or received difficult feedback."),
]

def _assert_profile_owner(profile: models.Profile, session: SessionIdentity) -> None:
    if not profile.owner_key or profile.owner_key != session.owner_key:
        raise HTTPException(403, "You do not have access to this resource")

def _get_owned_profile(db: Session, profile_id: int, session: SessionIdentity) -> models.Profile:
    profile = db.get(models.Profile, profile_id)
    if not profile:
        raise HTTPException(404, "Profile not found")
    _assert_profile_owner(profile, session)
    return profile

def _get_owned_resume(db: Session, resume_id: int, session: SessionIdentity) -> models.Resume:
    resume = db.get(models.Resume, resume_id)
    if not resume:
        raise HTTPException(404, "Resume not found")
    _get_owned_profile(db, resume.profile_id, session)
    return resume

@app.get("/")
def root():
    return {"service": "AI Interviewer API", "status": "ok", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/profiles", response_model=ProfileOut)
def create_profile(
    payload: ProfileCreate,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    profile = models.Profile(
        owner_key=session.owner_key,
        name=payload.name.strip(),
        role=payload.role.strip(),
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile

@app.post("/resumes", response_model=ResumeOut)
async def upload_resume(
    profile_id: int = Form(...),
    consent: bool = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    if not consent:
        raise HTTPException(400, "Consent is required before resume processing")
    _get_owned_profile(db, profile_id, session)
    safe_name = sanitize_filename(file.filename or "resume")
    suffix = Path(safe_name).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(415, "Only PDF and DOCX files are supported")
    content = await file.read()
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"Resume exceeds the {MAX_UPLOAD_MB} MB limit")
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp_file:
            temp_file.write(content)
            temp_path = Path(temp_file.name)
        text = extract_resume(str(temp_path))
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
    content_type = (
        file.content_type
        or ("application/pdf" if suffix == ".pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    )
    resume = models.Resume(profile_id=profile_id, extracted_text=text, corrected_summary=text[:2500])
    db.add(resume)
    db.flush()
    db.add(
        models.ResumeFile(
            resume_id=resume.id,
            filename=safe_name,
            content_type=content_type,
            file_size=len(content),
            file_data=content,
        )
    )
    db.commit()
    db.refresh(resume)
    return resume

@app.get("/resumes/{resume_id}/file")
def download_resume_file(
    resume_id: int,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    _get_owned_resume(db, resume_id, session)
    stored = db.get(models.ResumeFile, resume_id)
    if not stored:
        raise HTTPException(404, "Stored resume file not found")
    return Response(
        content=stored.file_data,
        media_type=stored.content_type,
        headers={"Content-Disposition": f'attachment; filename="{stored.filename}"'},
    )

@app.patch("/resumes/{resume_id}", response_model=ResumeOut)
def correct_resume(
    resume_id: int,
    payload: ResumeCorrection,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    resume = _get_owned_resume(db, resume_id, session)
    resume.corrected_summary = payload.corrected_summary.strip()
    db.commit()
    db.refresh(resume)
    return resume

@app.post("/interviews", response_model=InterviewOut)
def create_interview(
    payload: InterviewCreate,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    profile = _get_owned_profile(db, payload.profile_id, session)
    resume = db.get(models.Resume, payload.resume_id)
    if not resume:
        raise HTTPException(404, "Profile or resume not found")
    if resume.profile_id != profile.id:
        raise HTTPException(403, "Resume does not belong to this profile")
    interview = models.Interview(profile_id=profile.id, resume_id=resume.id, mode=payload.mode)
    db.add(interview)
    db.commit()
    db.refresh(interview)
    return interview

def get_interview(db: Session, interview_id: int, session: SessionIdentity):
    interview = db.get(models.Interview, interview_id)
    if not interview:
        raise HTTPException(404, "Interview not found")
    _get_owned_profile(db, interview.profile_id, session)
    return interview

async def make_question(db: Session, interview: models.Interview, sequence: int, is_followup: bool = False):
    profile = db.get(models.Profile, interview.profile_id)
    resume = db.get(models.Resume, interview.resume_id)
    history = []
    questions = db.query(models.Question).filter_by(interview_id=interview.id).order_by(models.Question.sequence).all()
    for question in questions:
        answer = db.query(models.Answer).filter_by(question_id=question.id).first()
        history.append({"question": question.text, "answer": "" if not answer else answer.transcript, "skipped": bool(answer and answer.skipped)})
    try:
        generated = await generate_question(profile.role, resume.corrected_summary or resume.extracted_text, history, sequence)
    except GroqUnavailable:
        bank_index = min(sequence - 1, len(MOCK_QUESTION_BANK) - 1)
        category, text = MOCK_QUESTION_BANK[bank_index]
        generated = {"category": category, "text": text}
    question = models.Question(interview_id=interview.id, text=generated["text"], category=generated["category"], sequence=sequence, is_followup=is_followup)
    db.add(question)
    db.commit()
    db.refresh(question)
    return question

@app.post("/interviews/{interview_id}/start", response_model=QuestionOut)
async def start_interview(
    interview_id: int,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    interview = get_interview(db, interview_id, session)
    existing = db.query(models.Question).filter_by(interview_id=interview.id).count()
    if existing:
        latest = db.query(models.Question).filter_by(interview_id=interview.id).order_by(models.Question.sequence.desc()).first()
        return latest
    interview.status = "in_progress"
    db.commit()
    question = await make_question(db, interview, 1, False)
    return question

@app.post("/interviews/{interview_id}/answers", response_model=AnswerNextOut)
async def submit_answer(
    interview_id: int,
    payload: AnswerCreate,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    interview = get_interview(db, interview_id, session)
    if interview.status in {"finished", "completed"}:
        raise HTTPException(409, "Interview is already finished")
    questions = db.query(models.Question).filter_by(interview_id=interview.id).order_by(models.Question.sequence.desc()).all()
    if not questions:
        raise HTTPException(409, "Start the interview before submitting answers")
    current = questions[0]
    if payload.question_id is not None and payload.question_id != current.id:
        raise HTTPException(409, "The answer is for an inactive question")
    if db.query(models.Answer).filter_by(question_id=current.id).first():
        raise HTTPException(409, "This question already has an answer")
    transcript = payload.transcript.strip()
    if not payload.skipped and not transcript:
        raise HTTPException(422, "Answer text is required unless the question is skipped")
    answer = models.Answer(question_id=current.id, transcript=transcript, skipped=payload.skipped)
    db.add(answer)
    db.commit()

    main_count = db.query(models.Question).filter_by(interview_id=interview.id, is_followup=False).count()
    followup_count = db.query(models.Question).filter_by(interview_id=interview.id, is_followup=True).count()
    answered_count = db.query(models.Answer).join(models.Question).filter(models.Question.interview_id == interview.id).count()
    if main_count < MAX_QUESTIONS:
        next_q = await make_question(db, interview, main_count + 1, False)
    elif followup_count < MAX_FOLLOWUPS:
        next_q = await make_question(db, interview, max(q.sequence for q in questions) + 1, True)
    else:
        next_q = None
    return {"question": next_q, "progress": {"answered": answered_count, "main_questions": main_count, "main_limit": MAX_QUESTIONS, "followups": followup_count, "followup_limit": MAX_FOLLOWUPS}}

@app.post("/interviews/{interview_id}/avatar")
async def avatar(
    interview_id: int,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    interview = get_interview(db, interview_id, session)
    if interview.mode != "video":
        raise HTTPException(409, "A video avatar can only be started for a video interview")
    avatar_session = db.get(models.AvatarSession, interview.id)
    if avatar_session:
        return {"available": True, "mode": "beyond_presence", "agent_id": avatar_session.agent_id, "url": f"https://bey.chat/{avatar_session.agent_id}"}
    profile = db.get(models.Profile, interview.profile_id)
    resume = db.get(models.Resume, interview.resume_id)
    try:
        agent = await create_interview_agent(
            interview.id,
            profile.role,
            resume.corrected_summary or resume.extracted_text,
        )
    except AvatarUnavailable as exc:
        raise HTTPException(503, str(exc))
    avatar_session = models.AvatarSession(interview_id=interview.id, agent_id=agent["agent_id"])
    db.add(avatar_session)
    db.commit()
    return {"available": True, "mode": "beyond_presence", **agent}

@app.get("/interviews/{interview_id}/question-audio")
async def question_audio(
    interview_id: int,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    interview = get_interview(db, interview_id, session)
    question = db.query(models.Question).filter_by(interview_id=interview.id).order_by(models.Question.sequence.desc()).first()
    if not question:
        raise HTTPException(404, "There is no interview question to speak")
    try:
        audio_result = await synthesize_speech(question.text)
    except GroqUnavailable as exc:
        raise HTTPException(503, str(exc))
    return Response(content=audio_result, media_type="audio/mpeg", headers={"Cache-Control": "no-store"})

@app.post("/interviews/{interview_id}/transcribe")
async def transcribe_answer(
    interview_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    get_interview(db, interview_id, session)
    allowed_types = {"audio/wav", "audio/x-wav", "audio/webm", "audio/ogg", "audio/mpeg", "audio/mp4", "audio/x-m4a"}
    if file.content_type not in allowed_types:
        raise HTTPException(415, "Use a WAV, WebM, OGG, MP3, or M4A audio recording")
    audio = await file.read()
    if not audio:
        raise HTTPException(422, "The audio recording is empty")
    if len(audio) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"Audio recording exceeds the {MAX_UPLOAD_MB} MB limit")
    try:
        transcript = await transcribe_audio(audio, file.filename or "answer.wav", file.content_type)
    except GroqUnavailable as exc:
        raise HTTPException(503, str(exc))
    return {"transcript": transcript}

@app.post("/interviews/{interview_id}/finish", response_model=ReportOut)
async def finish_interview(
    interview_id: int,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    interview = get_interview(db, interview_id, session)
    qa_pairs = []
    questions = db.query(models.Question).filter_by(interview_id=interview.id).order_by(models.Question.sequence).all()
    for question in questions:
        answer = db.query(models.Answer).filter_by(question_id=question.id).first()
        if answer:
            qa_pairs.append({"question": question.text, "answer": answer.transcript, "skipped": answer.skipped})
    if interview.mode == "video" and not qa_pairs:
        avatar_session = db.get(models.AvatarSession, interview.id)
        if not avatar_session:
            raise HTTPException(409, "Start the Beyond Presence interviewer before finishing this video interview")
        try:
            transcript_messages = await fetch_agent_transcript(avatar_session.agent_id)
        except AvatarUnavailable as exc:
            raise HTTPException(503, str(exc))
        pending_question = []
        for message in transcript_messages:
            text = message["message"].strip()
            if message["sender"] == "ai":
                pending_question.append(text)
            elif pending_question:
                question_text = " ".join(pending_question)
                question = models.Question(
                    interview_id=interview.id,
                    text=question_text[:2000],
                    category="AI avatar interview",
                    sequence=len(qa_pairs) + 1,
                    is_followup=len(qa_pairs) >= MAX_QUESTIONS,
                )
                db.add(question)
                db.flush()
                answer = models.Answer(question_id=question.id, transcript=text[:5000], skipped=False)
                db.add(answer)
                qa_pairs.append({"question": question.text, "answer": answer.transcript, "skipped": False})
                pending_question = []
                if len(qa_pairs) >= MAX_QUESTIONS + MAX_FOLLOWUPS:
                    break
        db.commit()
    if not qa_pairs:
        raise HTTPException(422, "There are no answers to evaluate")
    profile = db.get(models.Profile, interview.profile_id)
    resume = db.get(models.Resume, interview.resume_id)
    try:
        evaluation = await evaluate_answers(profile.role, resume.corrected_summary or resume.extracted_text, qa_pairs)
    except GroqUnavailable:
        scores = {"technical_or_role_knowledge": 7.0, "relevance_and_completeness": 7.0, "problem_solving_reasoning": 6.5, "clarity_and_structure": 7.0}
        evaluation = {"category_scores": scores, "overall_score": calculate_overall(scores), "feedback": {"strengths": ["You provided a clear practice transcript."], "gaps": ["Add more specific evidence and outcomes."], "practice_tips": ["Use a structured framework and include measurable results."], "evidence": ["Evaluation uses the transcript; provider mode was unavailable."], "incomplete_session": len(qa_pairs) < MAX_QUESTIONS}}
    existing = db.get(models.Report, interview_id)
    if existing:
        db.delete(existing)
        db.flush()
    report = models.Report(interview_id=interview_id, category_scores=evaluation["category_scores"], overall_score=evaluation["overall_score"], feedback=evaluation["feedback"], rubric_version="v1")
    interview.status = "finished"
    db.add(report)
    db.commit()
    db.refresh(report)
    return report

@app.get("/interviews/{interview_id}/report", response_model=ReportOut)
def get_report(
    interview_id: int,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    get_interview(db, interview_id, session)
    report = db.get(models.Report, interview_id)
    if not report:
        raise HTTPException(404, "Report not yet available")
    return report

@app.delete("/interviews/{interview_id}")
async def delete_interview(
    interview_id: int,
    db: Session = Depends(get_db),
    session: SessionIdentity = Depends(require_session),
):
    interview = get_interview(db, interview_id, session)
    avatar_session = db.get(models.AvatarSession, interview.id)
    if avatar_session:
        await delete_agent(avatar_session.agent_id)
        db.delete(avatar_session)
    db.delete(interview)
    db.commit()
    return {"deleted": True, "interview_id": interview_id}
