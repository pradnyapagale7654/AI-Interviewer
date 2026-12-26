import html
import time

import httpx
import streamlit as st
from streamlit_webrtc import WebRtcMode, webrtc_streamer
from app.auth_pages import render_login_page, render_signup_page
from app.config import API_BASE_URL
from app.landing_page import render_landing_page

API_URL = API_BASE_URL

st.set_page_config(page_title="AI Interviewer", page_icon="✦", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
.block-container { max-width: 1100px; padding-top: 2rem; }
.report-card { border: 1px solid #e2e8f0; border-radius: 14px; padding: 18px; background: #fff; color: #0f172a; }
.report-card b { color: #334155; }
.report-card h3 { color: #0f172a; margin: .4rem 0 0; }
.mock-avatar { height: 260px; border-radius: 16px; display:flex; align-items:center; justify-content:center;
background: linear-gradient(135deg,#172554,#3b82f6); color:white; font-size:60px; }
.extracted-resume-box { max-height: 280px; overflow-y: auto; padding: 1rem 1.1rem; border: 1px solid #cbd5e1; border-radius: 12px; background: #ffffff; color: #1e293b; font-size: .9rem; line-height: 1.65; white-space: pre-wrap; word-break: break-word; }
.uploaded-file-pill { display:inline-flex; align-items:center; gap:.45rem; margin:.25rem 0 .85rem; padding:.42rem .75rem; border:1px solid #bfdbfe; border-radius:999px; background:#eff6ff; color:#1e40af; font-size:.82rem; font-weight:600; }
.stApp:has(.interview-ui) { background:#f8fafc; color:#1e293b; color-scheme:light; }
.stApp:has(.interview-ui) .block-container { max-width:1120px; padding:1.25rem clamp(1rem,4vw,3rem) 3rem; }
.stApp:has(.interview-ui) [data-testid="stHeader"] { background:rgba(248,250,252,.94); color:#1e293b; }
.stApp:has(.interview-ui) .stMarkdown,.stApp:has(.interview-ui) label,.stApp:has(.interview-ui) p { color:#1e293b; font-family:'DM Sans',sans-serif; }
.stApp:has(.interview-ui) [data-testid="stCaptionContainer"],
.stApp:has(.interview-ui) [data-testid="stCaptionContainer"] p { color:#475569!important; }
.stApp:has(.interview-ui) [data-testid="stWidgetLabel"],
.stApp:has(.interview-ui) [data-testid="stWidgetLabel"] p,
.stApp:has(.interview-ui) [data-testid="stWidgetLabel"] label { color:#334155!important; font-weight:600; }
.stApp:has(.interview-ui) h1,.stApp:has(.interview-ui) h2,.stApp:has(.interview-ui) h3 { color:#0f172a; font-family:'Manrope','DM Sans',sans-serif; letter-spacing:-.035em; }
.stApp:has(.interview-ui) [data-testid="stTextInput"] [data-baseweb="input"],
.stApp:has(.interview-ui) [data-testid="stTextInput"] [data-baseweb="base-input"],
.stApp:has(.interview-ui) [data-testid="stTextArea"] [data-baseweb="textarea"],
.stApp:has(.interview-ui) [data-testid="stTextArea"] [data-baseweb="base-input"] {
    background:#fff!important; border-color:#cbd5e1!important; border-radius:11px!important; color:#1e293b!important;
}
.stApp:has(.interview-ui) [data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
.stApp:has(.interview-ui) [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within {
    border-color:#2563eb!important; box-shadow:0 0 0 3px #dbeafe!important;
}
.stApp:has(.interview-ui) [data-testid="stTextInput"] input,
.stApp:has(.interview-ui) [data-testid="stTextArea"] textarea {
    border-radius:11px; background:#fff!important; color:#0f172a!important; caret-color:#1d4ed8!important;
    -webkit-text-fill-color:#0f172a!important;
}
.stApp:has(.interview-ui) [data-testid="stTextInput"] input::placeholder,
.stApp:has(.interview-ui) [data-testid="stTextArea"] textarea::placeholder {
    color:#64748b!important; -webkit-text-fill-color:#64748b!important; opacity:1!important;
}
.stApp:has(.interview-ui) [data-testid="stFileUploaderDropzone"],
.stApp:has(.interview-ui) [data-testid="stFileUploader"] section {
    border:1.5px dashed #60a5fa!important; border-radius:15px!important; background:#eff6ff!important; color:#1e293b!important;
}
.stApp:has(.interview-ui) [data-testid="stFileUploaderDropzone"] span,
.stApp:has(.interview-ui) [data-testid="stFileUploaderDropzone"] small,
.stApp:has(.interview-ui) [data-testid="stFileUploaderDropzone"] div,
.stApp:has(.interview-ui) [data-testid="stFileUploader"] section span,
.stApp:has(.interview-ui) [data-testid="stFileUploader"] section small {
    color:#334155!important;
}
.stApp:has(.interview-ui) [data-testid="stFileUploaderDropzone"] button,
.stApp:has(.interview-ui) [data-testid="stFileUploader"] section button {
    background:#fff!important; color:#1d4ed8!important; border:1px solid #93c5fd!important;
    border-radius:10px!important; font-weight:700!important; min-height:40px; padding:.45rem 1rem!important;
}
.stApp:has(.interview-ui) [data-testid="stFileUploaderDropzone"] button:hover,
.stApp:has(.interview-ui) [data-testid="stFileUploader"] section button:hover,
.stApp:has(.interview-ui) [data-testid="stFileUploaderDropzone"] button:focus-visible {
    background:#dbeafe!important; color:#1e3a8a!important; border-color:#3b82f6!important;
}
.stApp:has(.interview-ui) [data-testid="stFileUploaderFile"],
.stApp:has(.interview-ui) [data-testid="stFileUploaderFileName"],
.stApp:has(.interview-ui) [data-testid="stFileUploaderFile"] small {
    color:#0f172a!important;
}
.stApp:has(.interview-ui) [data-testid="stFileUploaderDeleteBtn"] button {
    background:transparent!important; color:#475569!important; border:0!important; min-height:auto!important;
}
.stApp:has(.interview-ui) [data-testid="stFileUploaderDeleteBtn"] button:hover {
    background:#fee2e2!important; color:#b91c1c!important;
}
.stApp:has(.interview-ui) [data-testid="stRadio"] label,
.stApp:has(.interview-ui) [data-testid="stRadio"] label p,
.stApp:has(.interview-ui) [data-testid="stCheckbox"] label,
.stApp:has(.interview-ui) [data-testid="stCheckbox"] label p { color:#1e293b!important; }
.stApp:has(.interview-ui) [data-testid="stExpander"] details {
    border:1px solid #cbd5e1; border-radius:12px; background:#fff; color:#1e293b;
}
.stApp:has(.interview-ui) [data-testid="stExpander"] summary,
.stApp:has(.interview-ui) [data-testid="stExpander"] summary span,
.stApp:has(.interview-ui) [data-testid="stExpander"] summary p {
    color:#0f172a!important; font-weight:600;
}
.stApp:has(.interview-ui) [data-testid="stExpander"] summary:hover {
    background:#eff6ff!important; color:#1e40af!important;
}
.stApp:has(.interview-ui) [data-testid="stAlert"] { border-radius:13px; }
.stApp:has(.interview-ui) [data-testid="stMetricValue"],
.stApp:has(.interview-ui) [data-testid="stMetricLabel"] p { color:#0f172a!important; }
.stApp:has(.interview-ui) [data-testid="stButton"] button,
.stApp:has(.interview-ui) [data-testid="stFormSubmitButton"] button {
    border-radius:11px; min-height:43px; border:1px solid #bfdbfe!important;
    background:#fff!important; color:#1d4ed8!important; font-weight:700;
    transition:transform .18s ease,box-shadow .18s ease,background-color .18s ease,border-color .18s ease;
}
.stApp:has(.interview-ui) [data-testid="stButton"] button:hover,
.stApp:has(.interview-ui) [data-testid="stFormSubmitButton"] button:hover,
.stApp:has(.interview-ui) [data-testid="stButton"] button:focus-visible,
.stApp:has(.interview-ui) [data-testid="stFormSubmitButton"] button:focus-visible {
    background:#eff6ff!important; color:#1e40af!important; border-color:#60a5fa!important;
    transform:translateY(-1px); box-shadow:0 8px 20px #2563eb18!important; outline:none;
}
.stApp:has(.interview-ui) [data-testid="stButton"] button:active,
.stApp:has(.interview-ui) [data-testid="stFormSubmitButton"] button:active {
    background:#dbeafe!important; color:#1e3a8a!important; border-color:#3b82f6!important;
}
.stApp:has(.interview-ui) [data-testid="stButton"] button[kind="primary"],
.stApp:has(.interview-ui) [data-testid="stFormSubmitButton"] button[kind="primary"],
.stApp:has(.interview-ui) button[data-testid*="primary"] {
    color:#fff!important; background:linear-gradient(135deg,#2563eb,#1d4ed8)!important;
    border:1px solid #1d4ed8!important;
}
.stApp:has(.interview-ui) [data-testid="stButton"] button[kind="primary"]:hover,
.stApp:has(.interview-ui) [data-testid="stFormSubmitButton"] button[kind="primary"]:hover,
.stApp:has(.interview-ui) button[data-testid*="primary"]:hover,
.stApp:has(.interview-ui) [data-testid="stButton"] button[kind="primary"]:focus-visible,
.stApp:has(.interview-ui) [data-testid="stFormSubmitButton"] button[kind="primary"]:focus-visible {
    color:#fff!important; background:linear-gradient(135deg,#1d4ed8,#1e40af)!important;
    border-color:#1e40af!important; box-shadow:0 10px 22px #1d4ed838!important;
}
.stApp:has(.interview-ui) [data-testid="stButton"] button[kind="primary"]:active,
.stApp:has(.interview-ui) [data-testid="stFormSubmitButton"] button[kind="primary"]:active {
    color:#fff!important; background:#1e3a8a!important; border-color:#1e3a8a!important;
}
.stApp:has(.interview-ui) [data-testid="stButton"] button p,
.stApp:has(.interview-ui) [data-testid="stFormSubmitButton"] button p { color:inherit!important; }
[data-baseweb="select"] > div { background:#fff!important; color:#1e293b!important; border-color:#cbd5e1!important; }
[data-baseweb="select"] > div:hover, [data-baseweb="select"] > div:focus-within { border-color:#2563eb!important; }
[data-baseweb="popover"] [role="listbox"], [data-baseweb="menu"] { background:#fff!important; color:#1e293b!important; border:1px solid #e2e8f0!important; }
[data-baseweb="popover"] [role="option"], [data-baseweb="menu"] li { background:#fff!important; color:#1e293b!important; }
[data-baseweb="popover"] [role="option"]:hover,
[data-baseweb="popover"] [role="option"][aria-selected="true"],
[data-baseweb="menu"] li:hover { background:#eff6ff!important; color:#1d4ed8!important; }
.interview-ui { height:0; overflow:hidden; }
.interview-topbar { display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:.75rem 1rem; margin:.4rem 0 1.25rem; border:1px solid #e2e8f0; border-radius:15px; background:#fff; box-shadow:0 4px 14px #0f172a08; }
.interview-brand { display:flex; align-items:center; gap:.65rem; color:#0f172a; font:800 1rem 'Manrope','DM Sans',sans-serif; }
.interview-brand-mark { display:grid; place-items:center; width:35px; height:35px; border-radius:11px; color:#fff; background:linear-gradient(145deg,#3b82f6,#1d4ed8); font-size:.72rem; letter-spacing:.04em; }
.demo-banner { display:flex; align-items:center; gap:.8rem; padding:.85rem 1rem; margin:.2rem 0 1.2rem; border:1px solid #bfdbfe; border-radius:14px; background:linear-gradient(100deg,#eff6ff,#fff); color:#334155; }
.demo-banner-icon { display:grid; place-items:center; flex:0 0 35px; width:35px; height:35px; border-radius:11px; color:#1d4ed8; background:#dbeafe; font-size:.85rem; }
.demo-banner strong { color:#1e40af; font-size:.87rem; }
.demo-banner span { display:block; color:#64748b; font-size:.78rem; line-height:1.5; }
.priya-profile { display:flex; align-items:center; gap:.9rem; padding:1rem; margin:.85rem 0 1rem; border:1px solid #dbeafe; border-radius:16px; background:linear-gradient(105deg,#eff6ff,#fff 75%); }
.priya-avatar { width:58px; height:58px; flex:0 0 58px; border-radius:50%; object-fit:cover; border:3px solid #fff; box-shadow:0 3px 12px #0f172a20; }
.priya-name { color:#0f172a; font:800 .95rem 'Manrope','DM Sans',sans-serif; }
.priya-role { margin-top:.2rem; color:#64748b; font-size:.75rem; }
.priya-online { display:inline-flex; align-items:center; gap:.35rem; margin-top:.35rem; color:#15803d; font-size:.67rem; font-weight:700; }
.priya-online i { width:7px; height:7px; border-radius:50%; background:#22c55e; }
.priya-message { padding:1rem 1.1rem; border:1px solid #e2e8f0; border-left:3px solid #3b82f6; border-radius:4px 15px 15px 15px; background:#fff; color:#1e293b; box-shadow:0 7px 18px #0f172a08; font-size:1rem; line-height:1.75; }
.priya-typing { display:flex; align-items:center; gap:.55rem; width:max-content; padding:.75rem .95rem; border:1px solid #dbeafe; border-radius:5px 14px 14px 14px; background:#eff6ff; color:#1d4ed8; font-size:.78rem; font-weight:700; }
.typing-dots { display:inline-flex; gap:3px; }
.typing-dots i { width:5px; height:5px; border-radius:50%; background:#3b82f6; animation:typingPulse .85s infinite ease-in-out; }
.typing-dots i:nth-child(2) { animation-delay:.14s; }.typing-dots i:nth-child(3) { animation-delay:.28s; }
@keyframes typingPulse { 0%,60%,100% { transform:translateY(0);opacity:.45; } 30% { transform:translateY(-4px);opacity:1; } }
.question-meta { color:#64748b; font-size:.74rem; font-weight:700; letter-spacing:.04em; text-transform:uppercase; }
@media(max-width:640px) { .interview-topbar { align-items:flex-start;flex-direction:column; }.priya-profile { padding:.8rem; }.priya-avatar { width:50px;height:50px;flex-basis:50px; } }
@media(prefers-reduced-motion:reduce) { .typing-dots i { animation:none;opacity:1; }.stApp:has(.interview-ui) [data-testid="stButton"] button { transition:none; } }
</style>
""", unsafe_allow_html=True)

for key, default in {"profile_id": None, "resume_id": None, "resume_filename": None, "resume_extracted_text": "", "interview_id": None, "question": None, "question_audio": None, "question_audio_id": None, "video_agent": None, "video_agent_interview_id": None, "step": 0, "mode": None, "app_view": "landing", "authenticated": False, "demo_mode": False, "auth_token": None, "auth_user_id": None, "auth_user_name": None, "auth_user_email": None, "last_priya_question_id": None}.items():
    if key not in st.session_state:
        st.session_state[key] = default

if st.session_state.app_view == "landing":
    render_landing_page()
    st.stop()

if st.session_state.app_view == "login":
    account = render_login_page()
    if account:
        st.session_state.authenticated = True
        st.session_state.demo_mode = False
        st.session_state.auth_token = account["access_token"]
        st.session_state.auth_user_id = account["id"]
        st.session_state.auth_user_name = account["name"]
        st.session_state.auth_user_email = account["email"]
        st.session_state.app_view = "interview"
        st.rerun()
    st.stop()

if st.session_state.app_view == "signup":
    account = render_signup_page()
    if account:
        st.session_state.authenticated = True
        st.session_state.demo_mode = False
        st.session_state.auth_token = account["access_token"]
        st.session_state.auth_user_id = account["id"]
        st.session_state.auth_user_name = account["name"]
        st.session_state.auth_user_email = account["email"]
        st.session_state.app_view = "interview"
        st.rerun()
    st.stop()

if not st.session_state.authenticated and not st.session_state.demo_mode:
    st.session_state.app_view = "login"
    st.rerun()

if st.button("← Back to home", key="back_to_landing"):
    st.session_state.app_view = "landing"
    st.rerun()

if st.session_state.demo_mode:
    st.markdown(
        '<div class="demo-banner"><div class="demo-banner-icon">✦</div><div><strong>Demo access</strong><span>Explore the complete interview experience without creating an account.</span></div></div>',
        unsafe_allow_html=True,
    )
    if st.button("Exit demo", key="exit_demo"):
        st.session_state.demo_mode = False
        st.session_state.auth_token = None
        st.session_state.app_view = "landing"
        st.rerun()
elif st.session_state.authenticated:
    account_left, account_right = st.columns([5, 1])
    with account_left:
        st.caption(f"Signed in as {st.session_state.auth_user_name} · {st.session_state.auth_user_email}")
    with account_right:
        if st.button("Log out", key="logout"):
            st.session_state.authenticated = False
            st.session_state.auth_token = None
            st.session_state.auth_user_id = None
            st.session_state.auth_user_name = None
            st.session_state.auth_user_email = None
            st.session_state.app_view = "landing"
            st.rerun()

st.markdown('<div class="interview-ui" aria-hidden="true"></div>', unsafe_allow_html=True)
st.markdown('<div class="interview-topbar"><div class="interview-brand"><span class="interview-brand-mark">AI</span>AI Interviewer</div><span style="color:#64748b;font-size:.78rem">A focused space to practice with confidence</span></div>', unsafe_allow_html=True)
st.title("Your Interview Practice")
st.caption("Personalized practice and approximate guidance—not a hiring decision.")

steps = ["Profile", "Resume", "Summary", "Mode", "Interview", "Report"]
st.progress((st.session_state.step + 1) / len(steps))
st.write("  →  ".join([f"**{name}**" if i == st.session_state.step else name for i, name in enumerate(steps)]))


def _auth_headers() -> dict[str, str] | None:
    token = st.session_state.get("auth_token")
    if not token and st.session_state.demo_mode:
        try:
            response = httpx.post(f"{API_URL}/auth/demo", timeout=65)
            response.raise_for_status()
            token = response.json().get("access_token")
            if token:
                st.session_state.auth_token = token
        except (httpx.RequestError, httpx.HTTPStatusError, ValueError):
            st.error(f"Cannot reach the API at {API_URL}. Check that the backend is running and API_BASE_URL is set correctly.")
            return None
    if not token:
        st.error("Your session is missing or expired. Please log in again or restart demo mode.")
        return None
    return {"Authorization": f"Bearer {token}"}


def api(method: str, path: str, **kwargs):
    headers = dict(kwargs.pop("headers", None) or {})
    auth_headers = _auth_headers()
    if auth_headers is None:
        return None
    headers.update(auth_headers)
    try:
        response = httpx.request(method, f"{API_URL}{path}", headers=headers, timeout=65, **kwargs)
        if response.is_error:
            if response.status_code == 401:
                st.session_state.auth_token = None
            try:
                detail = response.json().get("error", {}).get("message", response.text)
            except Exception:
                detail = response.text
            st.error(detail)
            return None
        return response.json()
    except httpx.RequestError:
        st.error(f"Cannot reach the API at {API_URL}. Check that the backend is running and API_BASE_URL is set correctly.")
        return None

def api_audio(path: str):
    auth_headers = _auth_headers()
    if auth_headers is None:
        return None
    try:
        response = httpx.get(f"{API_URL}{path}", headers=auth_headers, timeout=65)
        if response.is_error:
            if response.status_code == 401:
                st.session_state.auth_token = None
            try:
                detail = response.json().get("error", {}).get("message", response.text)
            except Exception:
                detail = response.text
            st.warning(f"Question audio is unavailable: {detail}")
            return None
        return response.content
    except httpx.RequestError:
        st.error(f"Cannot reach the API at {API_URL}. Check that the backend is running and API_BASE_URL is set correctly.")
        return None

if st.session_state.step == 0:
    st.subheader("Create your practice profile")
    with st.form("profile_form", clear_on_submit=False):
        name = st.text_input("Name", max_chars=100, key="profile_name")
        role = st.text_input("Target role", placeholder="Python Developer", max_chars=100, key="profile_role")
        continue_clicked = st.form_submit_button("Continue", type="primary", use_container_width=True)
    if continue_clicked:
        name = (st.session_state.get("profile_name") or "").strip()
        role = (st.session_state.get("profile_role") or "").strip()
        if not name or not role:
            st.error("Name and target role are required.")
        else:
            profile = api("POST", "/profiles", json={"name": name, "role": role})
            if profile:
                st.session_state.profile_id = profile["id"]
                st.session_state.step = 1
                st.rerun()

elif st.session_state.step == 1:
    st.subheader("Upload your resume")
    uploaded = st.file_uploader("PDF or DOCX", type=["pdf", "docx"])
    if uploaded:
        file_kb = len(uploaded.getvalue()) / 1024
        st.markdown(
            f'<div class="uploaded-file-pill">📄 Selected: {html.escape(uploaded.name)} &nbsp;·&nbsp; {file_kb:.1f} KB</div>',
            unsafe_allow_html=True,
        )
    consent = st.checkbox("I consent to sending my resume and, if selected, interview audio/video to the configured external providers for this practice session")
    if st.button("Analyze resume", type="primary", use_container_width=True):
        if not uploaded:
            st.error("Choose a resume first.")
        elif not consent:
            st.error("Consent is required.")
        else:
            data = {"profile_id": str(st.session_state.profile_id), "consent": "true"}
            files = {"file": (uploaded.name, uploaded.getvalue(), uploaded.type)}
            resume = api("POST", "/resumes", data=data, files=files)
            if resume:
                st.session_state.resume_id = resume["id"]
                st.session_state.resume_filename = uploaded.name
                st.session_state.resume_extracted_text = resume.get("extracted_text", "")
                st.session_state.resume_summary = resume.get("corrected_summary") or st.session_state.resume_extracted_text
                st.session_state.step = 2
                st.rerun()

elif st.session_state.step == 2:
    st.subheader("Review extracted resume summary")
    if st.session_state.get("resume_filename"):
        st.markdown(
            f'<div class="uploaded-file-pill">📄 Uploaded file: {html.escape(st.session_state.resume_filename)}</div>',
            unsafe_allow_html=True,
        )
    extracted_text = st.session_state.get("resume_extracted_text") or st.session_state.get("resume_summary", "")
    if extracted_text:
        with st.expander("View extracted resume content", expanded=True):
            st.markdown(
                f'<div class="extracted-resume-box">{html.escape(extracted_text)}</div>',
                unsafe_allow_html=True,
            )
    corrected = st.text_area("Correct or minimize the information to share", value=st.session_state.get("resume_summary", ""), height=280)
    st.caption("You can edit this summary before it is sent to the interview provider.")
    if st.button("Save review", type="primary", use_container_width=True):
        if not corrected.strip():
            st.error("The resume summary cannot be empty.")
        else:
            resume = api("PATCH", f"/resumes/{st.session_state.resume_id}", json={"corrected_summary": corrected.strip()})
            if resume:
                st.session_state.resume_summary = corrected.strip()
                st.session_state.step = 3
                st.rerun()

elif st.session_state.step == 3:
    st.subheader("Choose interview mode")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Text interview\nAccessible and transcript-based. Recommended for every device.")
    with col2:
        st.markdown("### AI video interviewer\nTalk face-to-face with a Beyond Presence avatar. The conversation transcript is used for your report.")
    mode = st.radio("Mode", ["text", "video"], format_func=lambda x: x.title())
    if mode == "video":
        st.info("Video mode requires a valid Beyond Presence API key and an account with avatar access. Your spoken conversation is processed by the provider; appearance is not scored.")
    if st.button("Create interview", type="primary", use_container_width=True):
        interview = api("POST", "/interviews", json={"profile_id": st.session_state.profile_id, "resume_id": st.session_state.resume_id, "mode": mode})
        if interview:
            st.session_state.interview_id = interview["id"]
            st.session_state.mode = mode
            st.session_state.step = 4
            st.rerun()

elif st.session_state.step == 4:
    st.subheader("Interview")
    interview_id = st.session_state.interview_id
    video_agent = None
    if st.session_state.mode == "video":
        if st.session_state.video_agent_interview_id != interview_id:
            avatar = api("POST", f"/interviews/{interview_id}/avatar")
            st.session_state.video_agent = avatar if avatar and avatar.get("available") else None
            st.session_state.video_agent_interview_id = interview_id
        video_agent = st.session_state.video_agent
        if video_agent:
            st.markdown("### Your AI interviewer")
            st.caption("Allow camera and microphone access in the avatar player. Finish/end the call in the player before generating your report.")
            st.components.v1.iframe(video_agent["url"], height=680, scrolling=False)
            st.markdown(f"[Open the interviewer in a separate tab]({video_agent['url']})")
        else:
            st.warning("The Beyond Presence avatar could not be started. You can still use the local camera and voice fallback below.")

    if not video_agent and st.session_state.question is None:
        question = api("POST", f"/interviews/{interview_id}/start")
        if question:
            st.session_state.question = question

    question = None if video_agent else st.session_state.question
    if question:
        st.progress(min(question["sequence"] / 7, 1.0))
        st.markdown(f'<div class="question-meta">Question {question["sequence"]} &nbsp;·&nbsp; {html.escape(str(question["category"]))}</div>', unsafe_allow_html=True)
        st.markdown(
            '''<div class="priya-profile">
                <img class="priya-avatar" src="https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=180&h=180&q=85" alt="Priya, your AI interview coach">
                <div><div class="priya-name">Priya</div><div class="priya-role">Your AI interview coach</div><div class="priya-online"><i></i>Ready for your answer</div></div>
            </div>''',
            unsafe_allow_html=True,
        )
        message_slot = st.empty()
        if st.session_state.last_priya_question_id != question["id"]:
            message_slot.markdown(
                '<div class="priya-typing">Priya is typing<span class="typing-dots"><i></i><i></i><i></i></span></div>',
                unsafe_allow_html=True,
            )
            time.sleep(1.4)
            st.session_state.last_priya_question_id = question["id"]
        message_slot.markdown(
            f'<div class="priya-message">{html.escape(str(question["text"])).replace(chr(10), "<br>")}</div>',
            unsafe_allow_html=True,
        )

        if st.session_state.mode == "video":
            if st.button("Listen to question", key=f"speak-question-{question['id']}"):
                spoken_question = api_audio(f"/interviews/{interview_id}/question-audio")
                if spoken_question:
                    st.session_state.question_audio = spoken_question
                    st.session_state.question_audio_id = question["id"]
            if st.session_state.question_audio_id == question["id"] and st.session_state.question_audio:
                st.audio(st.session_state.question_audio, format="audio/mp3")

    if st.session_state.mode == "video" and not video_agent:
        st.markdown("### Live camera preview")
        st.caption("Select **START** in the video panel and allow camera access when your browser asks. Select **STOP** when you are done.")
        video_context = webrtc_streamer(
            key=f"interview-video-{interview_id}",
            mode=WebRtcMode.SENDONLY,
            rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]},
            media_stream_constraints={"video": True, "audio": False},
            async_processing=True,
        )
        if not video_context.state.playing:
            st.warning("Camera preview is off. Start it above, check browser camera permission, or switch to text mode.")

    answer_key = f"answer-text-{question['id']}" if question else "answer-text"
    if video_agent:
        submitted = False
        skipped = False
        finished = st.button("Finish video interview and generate feedback", type="primary", use_container_width=True)
    else:
        if st.session_state.mode == "video" and question:
            recording = st.audio_input("Record your spoken answer", sample_rate=16000, key=f"answer-audio-{question['id']}")
            if st.button("Transcribe recording", key=f"transcribe-answer-{question['id']}"):
                if not recording:
                    st.warning("Record an answer first, or type your answer below.")
                else:
                    transcript = api(
                        "POST",
                        f"/interviews/{interview_id}/transcribe",
                        files={"file": (recording.name or "answer.wav", recording.getvalue(), recording.type or "audio/wav")},
                    )
                    if transcript:
                        st.session_state[answer_key] = transcript["transcript"]
            answer_label = "Review or edit your transcribed answer"
        else:
            answer_label = "Your answer"
        answer = st.text_area(answer_label, height=180, max_chars=5000, key=answer_key)
        c1, c2, c3 = st.columns(3)
        with c1:
            submitted = st.button("Submit answer", type="primary", use_container_width=True)
        with c2:
            skipped = st.button("Skip", use_container_width=True)
        with c3:
            finished = st.button("Finish now", use_container_width=True)

    if submitted or skipped:
        payload = {"question_id": question["id"], "transcript": answer if submitted else "", "skipped": skipped}
        result = api("POST", f"/interviews/{interview_id}/answers", json=payload)
        if result:
            st.session_state.question = result["question"]
            st.session_state.question_audio = None
            st.session_state.question_audio_id = None
            if result["question"] is None:
                st.warning("The interview has reached its follow-up limit. Finish to receive the report.")
            else:
                st.rerun()

    if finished:
        report = api("POST", f"/interviews/{interview_id}/finish")
        if report:
            st.session_state.report = report
            st.session_state.step = 5
            st.rerun()

elif st.session_state.step == 5:
    st.subheader("Practice report")
    report = st.session_state.get("report")
    if report:
        st.metric("Overall practice score", f"{report['overall_score']:.1f} / 100")
        st.caption("Approximate feedback based on transcript evidence, not a validated hiring score.")
        scores = report["category_scores"]
        cols = st.columns(2)
        labels = {
            "technical_or_role_knowledge": "Technical / role knowledge",
            "relevance_and_completeness": "Relevance / completeness",
            "problem_solving_reasoning": "Problem-solving reasoning",
            "clarity_and_structure": "Clarity / structure",
        }
        for index, (key, value) in enumerate(scores.items()):
            with cols[index % 2]:
                st.markdown(f"<div class='report-card'><b>{labels[key]}</b><h3>{value:.1f} / 10</h3></div>", unsafe_allow_html=True)
        feedback = report["feedback"]
        for title, key in [("Strengths", "strengths"), ("Gaps", "gaps"), ("Practice tips", "practice_tips")]:
            items = feedback.get(key, [])
            if items:
                st.markdown(f"### {title}")
                for item in items:
                    st.write(f"- {item}")
        if feedback.get("incomplete_session"):
            st.warning("This was an incomplete session; the report is based only on answered questions.")
    c1, c2 = st.columns(2)
    if c1.button("Start another interview"):
        for key in ["profile_id", "resume_id", "resume_filename", "interview_id", "question", "resume_summary", "report"]:
            st.session_state[key] = None
        st.session_state.resume_extracted_text = ""
        st.session_state.mode = None
        st.session_state.question_audio = None
        st.session_state.question_audio_id = None
        st.session_state.video_agent = None
        st.session_state.video_agent_interview_id = None
        st.session_state.step = 0
        st.rerun()
    if c2.button("Delete saved session"):
        if api("DELETE", f"/interviews/{st.session_state.interview_id}"):
            st.success("Session and associated data deleted.")
            st.session_state.interview_id = None
