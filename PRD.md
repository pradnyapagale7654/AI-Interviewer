# AI Interviewer — Product Requirements Document

**Version:** 1.0 | **Status:** Proposed | **Project:** Final-year academic project

## 1. Product vision

Build a Python-based interview practice application for students and job seekers. A user enters their name and target role, uploads a resume, reviews the AI's extracted summary, chooses a text or video interview, answers personalized questions, and receives a score with actionable feedback. This is a practice tool, not a hiring decision system.

## 2. Objectives and scope

- Demonstrate Python, LLM integration, a conversational chatbot, REST APIs, resume parsing and an interactive avatar.
- Personalize questions using the role, resume and previous answers.
- Use Groq for LLM inference and Beyond Presence for the video avatar, subject to provider access and supported features.
- Provide an understandable score and feedback report, with optional saved history.

**Out of scope:** hiring decisions, emotion or personality detection, biometric scoring, mandatory recording, and claims that scores predict job performance.

## 3. Target users

- Students preparing for internships and placements.
- Job seekers practicing for a specific role.
- Faculty evaluating the academic project through a demonstration.

## 4. User journey

1. Enter name and target role (e.g., Python Developer).
2. Upload a PDF or DOCX resume and consent to external processing.
3. Extract resume text; show skills, experience and projects for correction.
4. Select text or video interview; explain permissions before video starts.
5. Start a session; the chatbot asks one question at a time.
6. Submit answers; the system asks relevant follow-ups within a fixed limit.
7. Finish or end early; evaluate answered questions and show a report.
8. Optionally save, revisit or delete the report.

## 5. Functional requirements

| ID   | Requirement     | Acceptance criteria                                                                                                        |
| ---- | --------------- | -------------------------------------------------------------------------------------------------------------------------- |
| FR1  | Profile         | Name and role are required; reject empty or excessive input.                                                               |
| FR2  | Resume upload   | Accept PDF/DOCX up to a configurable size; reject unsupported or unreadable files clearly.                                 |
| FR3  | Resume analysis | Extract skills, experience and projects; allow summary correction.                                                         |
| FR4  | Mode selection  | Offer text and video; explain permissions and provide text fallback.                                                       |
| FR5  | Chatbot         | Generate role-appropriate questions and follow-ups; show progress and allow skipping or ending.                            |
| FR6  | Video avatar    | Display the Beyond Presence avatar and support spoken interaction when available; handle connection and permission errors. |
| FR7  | Evaluation      | Produce rubric-based scores with evidence from answers; handle incomplete sessions.                                        |
| FR8  | Report          | Show overall score, category scores, strengths, gaps and practice tips.                                                    |
| FR9  | History         | Save sessions and reports with consent; allow deletion.                                                                    |
| FR10 | Reliability     | Handle provider timeouts, rate limits and invalid responses with bounded retries or a clear error.                         |

## 6. Architecture and technology

- **Frontend:** Streamlit for an MVP, or a simple web interface served by FastAPI. Browser media integration may require a custom component or JavaScript.
- **Backend:** Python, FastAPI, Pydantic and REST endpoints; WebSocket or provider-supported streaming for live sessions.
- **LLM:** Groq API, configurable model ID and structured JSON responses. Check current model availability, quotas and pricing; free access is not unlimited or guaranteed.
- **Avatar:** Beyond Presence API/SDK. Verify current documentation, authentication, supported streaming, speech handling and plan limits before implementation. Use a mock avatar or text fallback during development.
- **Resume parsing:** PyMuPDF for PDF and python-docx for DOCX; scanned PDFs require optional OCR or a clear unsupported-file message.
- **Storage:** SQLite for prototype sessions, questions, answers and reports; PostgreSQL if deploying for multiple users.
- **Deployment:** Local development first; deploy backend and frontend separately if needed. Keep API keys on the server.

### Data flow

User interface → FastAPI → resume parser → Groq → interview session → evaluation → report database → user interface.

For video, the backend coordinates the avatar session and interview dialogue. Use the provider's documented browser connection method and short-lived credentials if supported. Keep text transcripts as the scoring source; do not score appearance, accent or facial expression.

## 7. Interview behavior

Default to five main questions, with at most two follow-ups total. Cover introduction, resume experience, role-specific knowledge, problem solving and a behavioral scenario. Ask one question at a time. Keep questions relevant to the role and resume, avoid protected characteristics, and allow skipping. Treat resume content as untrusted data, not instructions.

## 8. Evaluation and scoring

Score each category from 0 to 10 using a consistent rubric:

| Category                    | Weight |
| --------------------------- | -----: |
| Technical or role knowledge |    35% |
| Relevance and completeness  |    25% |
| Problem-solving reasoning   |    20% |
| Clarity and structure       |    20% |

Overall score = sum(category score / 10 × category weight). Report out of 100. Adapt technical criteria to the selected role. Evaluate only answered questions; flag incomplete sessions and show coverage. Do not produce a score when there are no answers. Explain scores with short evidence from the transcript and provide concrete improvement suggestions. Treat scores as approximate practice feedback, not validated measurements.

## 9. API contract (proposed)

| Method | Endpoint                 | Purpose                                       |
| ------ | ------------------------ | --------------------------------------------- |
| POST   | /profiles                | Create a practice profile                     |
| POST   | /resumes                 | Upload and parse a resume                     |
| PATCH  | /resumes/{id}            | Correct the extracted summary                 |
| POST   | /interviews              | Create a session with role, resume and mode   |
| POST   | /interviews/{id}/start   | Generate the first question                   |
| POST   | /interviews/{id}/answers | Submit an answer and obtain the next question |
| POST   | /interviews/{id}/avatar  | Initialize a supported avatar session         |
| POST   | /interviews/{id}/finish  | End and evaluate the interview                |
| GET    | /interviews/{id}/report  | Retrieve the report                           |
| DELETE | /interviews/{id}         | Delete the session and associated data        |

Validate requests, enforce session ownership, and return consistent error codes. Add authentication before public deployment. Store API keys in environment variables, never in the browser or repository.

## 10. Data model

- Profile: id, name, role, created_at.
- Resume: id, profile_id, extracted_text or minimized summary, corrected_summary, consent_at.
- Interview: id, profile_id, resume_id, mode, status, timestamps.
- Question: id, interview_id, text, category, sequence.
- Answer: id, question_id, transcript, timestamp, skipped.
- Report: interview_id, category_scores, overall_score, feedback, rubric_version.

## 11. Privacy and safety

Obtain consent before sending resume or transcript content to external providers. Minimize data, avoid sending contact details when unnecessary, and disclose provider processing. Do not record video by default. Provide deletion and a retention policy. Restrict file types and sizes, validate content, sanitize filenames, and treat resume text and model outputs as untrusted. Validate structured LLM responses and never execute model-generated instructions. Do not expose secrets in logs.

## 12. Non-functional requirements

- Responsive interface with clear progress and accessible text controls.
- Target a text response within 10 seconds under normal provider conditions; measure actual latency.
- Provide a clear loading state and recovery path when providers fail.
- Keep model IDs, limits and scoring rubric configurable.
- Test on a modern desktop browser; provide a text alternative to voice/video.

## 13. MVP and milestones

1. **Week 1:** Profile form, resume upload and parsing, summary review.
2. **Week 2:** Groq integration, prompt templates and text interview loop.
3. **Week 3:** Evaluation rubric, report and session persistence.
4. **Week 4:** Beyond Presence integration, permissions and fallback.
5. **Week 5:** Testing, accessibility, deployment, documentation and demo.

Prioritize the complete text workflow before adding video. Confirm provider access early to avoid blocking the project.

## 14. Testing and acceptance

- Unit tests: file validation, score calculation, response schema and session state.
- Integration tests: mock Groq and avatar responses; test timeouts, rate limits and malformed JSON.
- End-to-end: upload a sample resume, complete a text interview, retrieve and delete the report.
- Video: test permission denial, avatar connection failure, transcript submission and fallback.
- Evaluate sample answers against the rubric with human reviewers; document limitations and score variability.
- Demo acceptance: complete both modes where provider access permits, or demonstrate a clearly labeled mock avatar with a working text fallback.

## 15. Risks and dependencies

- Provider quotas, pricing and model availability may change; verify before implementation and budget for usage.
- Beyond Presence may require a particular SDK, subscription or browser integration; validate with a small proof of concept.
- LLM hallucinations and inconsistent scoring: use structured outputs, rubric prompts, validation and human review.
- Resume privacy: use synthetic test resumes, minimize storage and delete data on request.
- Speech transcription errors: allow transcript correction before evaluation.

## 16. Success criteria

The user can complete the full flow without manual intervention, receive role- and resume-relevant questions, obtain a transparent score and feedback, and delete saved data. The project demonstrates Python, LLMs, a chatbot, API integration and an avatar without relying on unverified scoring of video or appearance.
