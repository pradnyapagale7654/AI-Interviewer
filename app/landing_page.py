"""Premium, Streamlit-native landing page for AI Interviewer."""

import streamlit as st


_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
html { scroll-behavior: smooth; }
.stApp:has(.landing-page) { background: #fff; color: #1e293b; color-scheme: light; }
.stApp:has(.landing-page) .block-container {
    max-width: 1320px; padding: 1rem clamp(1rem, 4vw, 3.5rem) 3rem;
}
.stApp:has(.landing-page) [data-testid="stHeader"] { background: rgba(255,255,255,.92); color: #1e293b; }
.stApp:has(.landing-page) .stMarkdown { font-family: 'DM Sans', sans-serif; color: #1e293b; }
.stApp:has(.landing-page) h1, .stApp:has(.landing-page) h2, .stApp:has(.landing-page) h3 {
    color: #0f172a; font-family: 'Manrope', 'DM Sans', sans-serif; letter-spacing: -.035em;
}
.stApp:has(.landing-page) [data-testid="stButton"] button {
    border-radius: 12px; min-height: 46px; padding: .65rem 1.15rem;
    border: 1px solid #bfdbfe; color: #1d4ed8; background: #fff;
    font-weight: 700; transition: transform .2s ease, box-shadow .2s ease, background-color .2s ease, border-color .2s ease;
}
.stApp:has(.landing-page) [data-testid="stButton"] button:hover,
.stApp:has(.landing-page) [data-testid="stButton"] button:focus-visible {
    transform: translateY(-2px); box-shadow: 0 10px 24px rgba(37,99,235,.15);
    border-color: #60a5fa; background: #eff6ff; color: #1e40af; outline: none;
}
.stApp:has(.landing-page) [data-testid="stButton"] button:active {
    background: #dbeafe; color: #1e3a8a; border-color: #3b82f6;
}
.stApp:has(.landing-page) [data-testid="stButton"] button[kind="primary"],
.stApp:has(.landing-page) button[data-testid*="primary"] {
    color: #fff; background: linear-gradient(135deg, #2563eb, #1d4ed8); border: 1px solid #1d4ed8;
    box-shadow: 0 9px 20px rgba(37,99,235,.22);
}
.stApp:has(.landing-page) [data-testid="stButton"] button[kind="primary"]:hover,
.stApp:has(.landing-page) button[data-testid*="primary"]:hover,
.stApp:has(.landing-page) [data-testid="stButton"] button[kind="primary"]:focus-visible {
    color: #fff; background: linear-gradient(135deg, #1d4ed8, #1e40af); border-color: #1e40af;
    box-shadow: 0 12px 26px rgba(29,78,216,.28);
}
.stApp:has(.landing-page) [data-testid="stButton"] button[kind="primary"]:active {
    color: #fff; background: #1e3a8a; border-color: #1e3a8a;
}
.stApp:has(.landing-page) [data-testid="stButton"] button p { color: inherit; }
.landing-page { height: 0; overflow: hidden; }
.lp-nav { display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:.3rem 0 1rem; }
.lp-brand { display:flex; align-items:center; gap:.65rem; color:#0f172a; font:800 1.05rem 'Manrope',sans-serif; white-space:nowrap; }
.lp-brand-mark { display:grid; place-items:center; width:38px; height:38px; border-radius:12px; color:white; background:linear-gradient(145deg,#3b82f6,#1d4ed8); box-shadow:0 8px 18px #2563eb30; font-size:1.1rem; }
.lp-links { display:flex; justify-content:center; align-items:center; gap:clamp(.8rem,2.2vw,2rem); }
.lp-links a, .lp-footer a { color:#475569; text-decoration:none; font-size:.9rem; font-weight:600; transition:color .2s ease; }
.lp-links a:hover, .lp-footer a:hover { color:#2563eb; }
.lp-eyebrow { display:inline-flex; align-items:center; gap:.5rem; border:1px solid #dbeafe; border-radius:999px; padding:.42rem .8rem; background:#eff6ff; color:#1d4ed8; font-size:.79rem; font-weight:700; letter-spacing:.02em; }
.lp-pulse { width:8px;height:8px;border-radius:50%;background:#3b82f6;box-shadow:0 0 0 4px #bfdbfe; }
.lp-hero { position:relative; overflow:hidden; display:grid; grid-template-columns:1.02fr .98fr; align-items:center; gap:2.5rem; padding:4.1rem 0 4.6rem; }
.lp-hero:before { content:''; position:absolute; z-index:0; width:520px; height:520px; border-radius:50%; right:-130px; top:-95px; background:radial-gradient(circle,#eff6ff 0,#f8fbff 48%,transparent 72%); }
.lp-hero-copy, .lp-dashboard { position:relative; z-index:1; }
.lp-hero h1 { margin:1.15rem 0 1rem; max-width:650px; color:#0f172a; font-size:clamp(2.55rem,5.4vw,4.65rem); line-height:1.08; font-weight:800; }
.lp-hero h1 span { color:#2563eb; }
.lp-hero-copy > p { max-width:590px; color:#64748b; font-size:1.08rem; line-height:1.8; margin:0; }
.lp-hero-note { display:flex; align-items:center; gap:.55rem; margin-top:1.35rem; color:#64748b; font-size:.84rem; }
.lp-hero-note b { color:#334155; }
.lp-dashboard { padding:1.25rem; border:1px solid #e2e8f0; border-radius:24px; background:rgba(255,255,255,.88); box-shadow:0 28px 80px rgba(15,23,42,.12),0 4px 14px rgba(37,99,235,.05); transform:rotate(.5deg); }
.lp-dash-head { display:flex; justify-content:space-between; align-items:center; padding:.3rem .15rem 1rem; }
.lp-dash-title { color:#0f172a; font-size:.9rem; font-weight:800; }
.lp-live { color:#15803d; background:#dcfce7; border-radius:999px; padding:.35rem .6rem; font-size:.68rem; font-weight:800; }
.lp-dash-main { display:grid; grid-template-columns:1fr 1fr; gap:.75rem; }
.lp-assistant { grid-column:1/-1; display:flex; align-items:center; gap:1rem; border-radius:17px; padding:1.1rem; color:#fff; background:linear-gradient(120deg,#0f172a,#1e40af 72%,#3b82f6); }
.lp-orb { flex:0 0 56px; width:56px;height:56px;display:grid;place-items:center;border-radius:18px;background:#ffffff1c;border:1px solid #ffffff35;font-size:1.6rem; }
.lp-assistant small { opacity:.72; font-size:.7rem; }
.lp-assistant b { display:block; margin:.22rem 0; font-size:.96rem; }
.lp-assistant p { margin:0; opacity:.8; font-size:.74rem; }
.lp-mini-card { min-height:105px; padding:.9rem; border:1px solid #edf2f7; border-radius:15px; background:#fff; }
.lp-mini-label { color:#64748b; font-size:.7rem; font-weight:600; }
.lp-score-line { display:flex; align-items:baseline; gap:.28rem; margin:.48rem 0; color:#0f172a; }
.lp-score-line strong { font:800 1.7rem 'Manrope',sans-serif; }
.lp-score-line span { color:#94a3b8; font-size:.7rem; }
.lp-score-pill { margin-left:auto; color:#15803d; background:#dcfce7; border-radius:999px; padding:.2rem .4rem; font-size:.64rem; font-weight:800; }
.lp-bars { display:grid; gap:.48rem; margin-top:.7rem; }
.lp-bar-row { display:grid; grid-template-columns:72px 1fr 23px; align-items:center; gap:.4rem; color:#64748b; font-size:.62rem; }
.lp-bar { height:6px; border-radius:9px; background:#eff6ff; overflow:hidden; }
.lp-bar i { display:block; height:100%; border-radius:inherit; background:linear-gradient(90deg,#60a5fa,#2563eb); }
.lp-resume { display:flex; align-items:center; gap:.65rem; margin-top:.75rem; padding:.75rem; border-radius:13px; background:#f8fafc; }
.lp-file { display:grid;place-items:center;width:32px;height:36px;border-radius:8px;background:#dbeafe;color:#2563eb;font-weight:800;font-size:.67rem; }
.lp-resume b { display:block; color:#334155; font-size:.73rem; }
.lp-resume span { color:#94a3b8; font-size:.65rem; }
.lp-section { padding:5rem 0; scroll-margin-top:1.5rem; }
.lp-section-soft { position:relative; margin:0 calc(-1 * clamp(1rem,4vw,3.5rem)); padding:5rem clamp(1rem,4vw,3.5rem); background:#f8fafc; }
.lp-section-head { max-width:680px; margin:0 auto 2.5rem; text-align:center; }
.lp-kicker { color:#2563eb; text-transform:uppercase; font-size:.73rem; font-weight:800; letter-spacing:.14em; }
.lp-section-head h2 { margin:.55rem 0 .75rem; color:#0f172a; font-size:clamp(1.8rem,3.5vw,2.65rem); line-height:1.2; font-weight:800; }
.lp-section-head p { margin:0; color:#64748b; font-size:1rem; line-height:1.7; }
.lp-stats { display:grid; grid-template-columns:repeat(4,1fr); gap:1rem; }
.lp-stat { padding:1.35rem 1.4rem; border:1px solid #e2e8f0; border-radius:17px; background:#fff; box-shadow:0 5px 16px #0f172a08; }
.lp-stat-icon { display:grid;place-items:center;width:38px;height:38px;margin-bottom:.9rem;border-radius:12px;background:#eff6ff;font-size:1.05rem; }
.lp-stat b { display:block; color:#0f172a; font:800 1.12rem 'Manrope',sans-serif; }
.lp-stat span { display:block; margin-top:.3rem; color:#64748b; font-size:.82rem; }
.lp-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:1rem; }
.lp-feature { min-height:205px; padding:1.45rem; border:1px solid #e2e8f0; border-radius:18px; background:#fff; box-shadow:0 5px 18px #0f172a08; transition:transform .24s ease,box-shadow .24s ease,border-color .24s ease; }
.lp-feature:hover { transform:translateY(-5px); border-color:#bfdbfe; box-shadow:0 18px 35px #2563eb16; }
.lp-feature-icon { display:grid;place-items:center;width:46px;height:46px;margin-bottom:1.1rem;border-radius:14px;background:linear-gradient(145deg,#eff6ff,#dbeafe);font-size:1.3rem; }
.lp-feature h3 { margin:0 0 .55rem; color:#0f172a; font-size:1rem; font-weight:800; letter-spacing:-.02em; }
.lp-feature p { margin:0; color:#64748b; font-size:.86rem; line-height:1.65; }
.lp-steps { display:grid; grid-template-columns:repeat(3,1fr); gap:1.1rem; counter-reset:journey; }
.lp-step { position:relative; min-height:150px; padding:1.3rem 1.35rem; border:1px solid #e2e8f0; border-radius:17px; background:#fff; transition:transform .2s ease,box-shadow .2s ease; }
.lp-step:hover { transform:translateY(-4px); box-shadow:0 14px 28px #0f172a0c; }
.lp-step-num { color:#2563eb; font:800 1.15rem 'Manrope',sans-serif; }
.lp-step h3 { margin:.6rem 0 .4rem; color:#0f172a; font-size:.98rem; font-weight:800; }
.lp-step p { margin:0; color:#64748b; font-size:.82rem; line-height:1.6; }
.lp-mode-grid { display:grid; grid-template-columns:1fr 1fr; gap:1.2rem; }
.lp-mode { position:relative; overflow:hidden; min-height:260px; padding:1.7rem; border:1px solid #dbeafe; border-radius:21px; background:linear-gradient(145deg,#fff,#f1f7ff); }
.lp-mode.text-mode { border-color:#e2e8f0; background:linear-gradient(145deg,#fff,#f8fafc); }
.lp-mode:after { content:''; position:absolute; width:175px;height:175px;right:-55px;bottom:-78px;border-radius:50%;background:#dbeafe80; }
.lp-mode.text-mode:after { background:#e2e8f080; }
.lp-mode-icon { display:grid;place-items:center;width:52px;height:52px;border-radius:16px;background:#dbeafe;font-size:1.5rem; }
.lp-mode h3 { margin:1.1rem 0 .55rem; color:#0f172a; font:800 1.25rem 'Manrope',sans-serif; }
.lp-mode p { max-width:410px; margin:0 0 1rem; color:#64748b; font-size:.9rem; line-height:1.65; }
.lp-mode ul { position:relative;z-index:1;display:flex;flex-wrap:wrap;gap:.5rem;list-style:none;padding:0;margin:0; }
.lp-mode li { padding:.42rem .62rem;border:1px solid #dbeafe;border-radius:999px;background:#fff;color:#475569;font-size:.72rem;font-weight:700; }
.lp-score-layout { display:grid; grid-template-columns:.85fr 1.15fr; align-items:center; gap:2.5rem; }
.lp-score-copy h2 { margin:.55rem 0 .85rem; color:#0f172a; font:800 clamp(1.8rem,3.2vw,2.55rem)/1.18 'Manrope',sans-serif; letter-spacing:-.04em; }
.lp-score-copy p { color:#64748b; line-height:1.75; }
.lp-check { display:flex; gap:.65rem; margin:.75rem 0; color:#475569; font-size:.88rem; }
.lp-check i { color:#2563eb; font-style:normal; font-weight:800; }
.lp-scorecard { padding:1.35rem; border:1px solid #e2e8f0; border-radius:22px; background:#fff; box-shadow:0 22px 55px #0f172a12; }
.lp-score-top { display:flex; align-items:center; justify-content:space-between; gap:1rem; padding-bottom:1rem; border-bottom:1px solid #f1f5f9; }
.lp-score-top small { display:block;color:#64748b;font-size:.73rem; }
.lp-score-top h3 { margin:.25rem 0 0;color:#0f172a;font:800 1.05rem 'Manrope',sans-serif; }
.lp-sample-tag { color:#1d4ed8;background:#eff6ff;border-radius:999px;padding:.42rem .68rem;font-size:.68rem;font-weight:800;white-space:nowrap; }
.lp-score-content { display:grid;grid-template-columns:.75fr 1.25fr;gap:1.1rem;padding:1rem 0; }
.lp-overall { display:flex;flex-direction:column;align-items:center;justify-content:center;border-radius:16px;background:#f8fafc;padding:.9rem; }
.lp-ring { display:grid;place-items:center;width:104px;height:104px;border-radius:50%;background:conic-gradient(#2563eb 0 85%,#dbeafe 85% 100%);position:relative; }
.lp-ring:before { content:'';position:absolute;inset:8px;border-radius:50%;background:#fff; }
.lp-ring div { position:relative;text-align:center;color:#0f172a;font:800 1.3rem 'Manrope',sans-serif; }
.lp-ring small { display:block;color:#64748b;font:600 .6rem 'DM Sans',sans-serif; }
.lp-overall > span { margin-top:.65rem;color:#64748b;font-size:.72rem;font-weight:700; }
.lp-score-metrics { display:grid;gap:.6rem;align-content:center; }
.lp-metric { display:grid;grid-template-columns:1fr auto;gap:.4rem;color:#475569;font-size:.72rem; }
.lp-metric b { color:#0f172a; }
.lp-metric .lp-bar { grid-column:1/-1;height:5px; }
.lp-feedback-grid { display:grid;grid-template-columns:1fr 1fr;gap:.65rem; }
.lp-feedback { padding:.8rem;border-radius:13px;background:#f8fafc; }
.lp-feedback b { display:block;margin-bottom:.4rem;color:#334155;font-size:.72rem; }
.lp-feedback span { display:block;color:#64748b;font-size:.68rem;line-height:1.5; }
.lp-feedback.project { grid-column:1/-1;background:#eff6ff; }
.lp-about { display:grid;grid-template-columns:.8fr 1.2fr;align-items:center;gap:2rem;padding:2rem;border:1px solid #dbeafe;border-radius:22px;background:linear-gradient(110deg,#eff6ff,#fff 68%); }
.lp-about-mark { display:flex;align-items:center;gap:.9rem;color:#0f172a;font:800 1.25rem 'Manrope',sans-serif; }
.lp-about-mark span { display:grid;place-items:center;width:52px;height:52px;border-radius:16px;color:white;background:linear-gradient(145deg,#3b82f6,#1d4ed8);font-size:1.45rem; }
.lp-about p { margin:0;color:#64748b;line-height:1.75;font-size:.92rem; }
.lp-final-cta { position:relative;overflow:hidden;padding:3.6rem 2rem;text-align:center;border-radius:26px;color:#fff;background:radial-gradient(ellipse at 80% 10%,#60a5fa66,transparent 32%),linear-gradient(120deg,#0f172a,#1e40af 72%,#2563eb); }
.lp-final-cta h2 { max-width:760px;margin:0 auto .8rem;color:#fff;font:800 clamp(1.9rem,4vw,2.9rem)/1.18 'Manrope',sans-serif;letter-spacing:-.04em; }
.lp-final-cta p { max-width:650px;margin:0 auto;color:#dbeafe;line-height:1.7; }
.lp-final-cta .lp-cta-note { margin-top:.95rem;color:#bfdbfe;font-size:.75rem; }
.lp-footer { display:grid;grid-template-columns:1.5fr 1fr 1fr;gap:2rem;padding:2.8rem 0 1rem;border-top:1px solid #e2e8f0; }
.lp-footer-about p { max-width:360px;color:#64748b;line-height:1.65;font-size:.82rem; }
.lp-footer h4 { margin:.15rem 0 .85rem;color:#0f172a;font:800 .84rem 'Manrope',sans-serif; }
.lp-footer-links { display:grid;gap:.6rem; }
.lp-footer a { font-size:.8rem; }
.lp-copyright { grid-column:1/-1;padding-top:1rem;border-top:1px solid #f1f5f9;color:#94a3b8;font-size:.72rem; }
@media (max-width: 900px) {
    .lp-hero { gap:1.5rem; padding:3rem 0; }
    .lp-grid { grid-template-columns:repeat(2,1fr); }
    .lp-score-layout { gap:1.5rem; }
}
@media (max-width: 680px) {
    .lp-nav { align-items:flex-start; flex-wrap:wrap; }
    .lp-nav .lp-links { order:3;width:100%;justify-content:space-between;gap:.45rem;padding:.65rem 0 .2rem; }
    .lp-nav .lp-links a { font-size:.75rem; }
    .lp-hero { grid-template-columns:1fr; padding:2.5rem 0 3rem; }
    .lp-hero h1 { font-size:clamp(2.45rem,12vw,3.5rem); }
    .lp-dashboard { transform:none; }
    .lp-stats { grid-template-columns:repeat(2,1fr); }
    .lp-section, .lp-section-soft { padding-top:3.5rem;padding-bottom:3.5rem; }
    .lp-grid, .lp-steps { grid-template-columns:1fr; }
    .lp-feature { min-height:0; }
    .lp-mode-grid, .lp-score-layout, .lp-about { grid-template-columns:1fr; }
    .lp-score-layout { gap:1.4rem; }
    .lp-footer { grid-template-columns:1fr 1fr;gap:1.5rem; }
    .lp-footer-about { grid-column:1/-1; }
    .lp-final-cta { padding:2.7rem 1.25rem; }
}
@media (prefers-reduced-motion: reduce) {
    html { scroll-behavior:auto; }
    *, *::before, *::after { transition:none !important; animation:none !important; }
}
</style>
"""


_FEATURES = [
    ("✦", "AI-Powered Interviews", "Practice with AI-generated interview questions tailored to your job role."),
    ("▤", "Resume Analysis", "AI analyzes your uploaded resume to understand your experience, skills, and projects."),
    ("◉", "Video Interview", "Experience a video-based mock interview with the existing video interview mode."),
    ("⌨", "Text Interview", "Practice answering interview questions through an accessible text-based interface."),
    ("↗", "Instant Performance Feedback", "Receive feedback on every answer along with an overall performance score."),
    ("◎", "Skill Gap Analysis", "Identify missing skills and get project recommendations to help you improve."),
]

_STEPS = [
    ("01", "Enter Your Details", "Enter your name and the job role you are targeting."),
    ("02", "Upload Your Resume", "Upload your resume so the AI can understand your skills and experience."),
    ("03", "Choose Interview Mode", "Select either a video interview or a text interview."),
    ("04", "Start Your AI Interview", "Answer personalized questions in a 5-minute interview session."),
    ("05", "Get Your Scorecard", "Receive an overall score and detailed feedback on every answer."),
    ("06", "Improve Your Skills", "Discover missing skills and get a recommended project to strengthen your profile."),
]


def _open_login() -> None:
    """Open account sign-in without changing interview progress."""
    st.session_state.app_view = "login"


def _open_signup() -> None:
    """Open account creation without changing interview progress."""
    st.session_state.app_view = "signup"


def _start_demo() -> None:
    """Open the existing interview workflow in its no-account demo mode."""
    st.session_state.demo_mode = True
    st.session_state.authenticated = False
    st.session_state.auth_token = None
    st.session_state.auth_user_id = None
    st.session_state.auth_user_name = None
    st.session_state.auth_user_email = None
    st.session_state.app_view = "interview"


def render_landing_page() -> None:
    """Render the landing page and route its CTAs to login or the demo flow."""
    st.markdown(_CSS, unsafe_allow_html=True)
    st.markdown('<div class="landing-page" aria-hidden="true"></div>', unsafe_allow_html=True)

    nav_left, nav_center, nav_right = st.columns([1.2, 2.9, 1.7], vertical_alignment="center")
    with nav_left:
        st.markdown(
            '<div class="lp-brand"><span class="lp-brand-mark">✦</span>AI Interviewer</div>',
            unsafe_allow_html=True,
        )
    with nav_center:
        st.markdown(
            """<nav class="lp-links" aria-label="Main navigation">
                <a href="#home">Home</a><a href="#features">Features</a>
                <a href="#how-it-works">How It Works</a><a href="#about">About</a>
            </nav>""",
            unsafe_allow_html=True,
        )
    with nav_right:
        login_col, start_col = st.columns([.8, 1.2], gap="small")
        with login_col:
            st.button("Log in", use_container_width=True, on_click=_open_login, key="landing_nav_login")
        with start_col:
            st.button("Get Started", type="primary", use_container_width=True, on_click=_open_signup, key="landing_nav_start")

    hero_left, hero_right = st.columns([1.02, .98], gap="large", vertical_alignment="center")
    with hero_left:
        st.markdown(
            """<section class="lp-hero-copy" id="home">
                <div class="lp-eyebrow"><i class="lp-pulse"></i> A smarter way to prepare</div>
                <h1>Your Next Interview.<br><span>Your Best Performance.</span></h1>
                <p>Prepare smarter with AI-powered mock interviews. Practice with personalized questions, receive instant feedback, discover your skill gaps, and become interview-ready.</p>
                <div class="lp-hero-note"><b>5-minute sessions</b><span>·</span><b>Two ways to practice</b><span>·</span><b>Built around you</b></div>
            </section>""",
            unsafe_allow_html=True,
        )
        cta_start, cta_demo, cta_explore = st.columns([1.35, 1, 1], gap="small")
        with cta_start:
            st.button("Start Your Interview  →", type="primary", use_container_width=True, on_click=_open_signup, key="landing_hero_start")
        with cta_demo:
            st.button("Try Demo", use_container_width=True, on_click=_start_demo, key="landing_hero_demo")
        with cta_explore:
            st.markdown('<a class="lp-explore-button" href="#features">Explore Features&nbsp; ↓</a>', unsafe_allow_html=True)
    with hero_right:
        st.markdown(
            """<div class="lp-dashboard" aria-label="Illustrative interview dashboard preview">
                <div class="lp-dash-head"><span class="lp-dash-title">Your practice workspace</span><span class="lp-live">●&nbsp; READY TO PRACTICE</span></div>
                <div class="lp-dash-main">
                    <div class="lp-assistant"><div class="lp-orb">✦</div><div><small>AI INTERVIEW ASSISTANT</small><b>Let's get you interview-ready.</b><p>Personalized practice, one question at a time.</p></div></div>
                    <div class="lp-mini-card"><div class="lp-mini-label">PRACTICE SESSION</div><div class="lp-score-line"><strong>05:00</strong><span>minutes</span><i class="lp-score-pill">2 modes</i></div><div class="lp-bar"><i style="width:62%"></i></div></div>
                    <div class="lp-mini-card"><div class="lp-mini-label">PERFORMANCE SNAPSHOT</div><div class="lp-bars">
                        <div class="lp-bar-row"><span>Answer quality</span><div class="lp-bar"><i style="width:82%"></i></div><b>8.2</b></div>
                        <div class="lp-bar-row"><span>Clarity</span><div class="lp-bar"><i style="width:74%"></i></div><b>7.4</b></div>
                        <div class="lp-bar-row"><span>Role skills</span><div class="lp-bar"><i style="width:88%"></i></div><b>8.8</b></div>
                    </div></div>
                </div>
                <div class="lp-resume"><div class="lp-file">PDF</div><div><b>Resume insights</b><span>Experience · skills · projects</span></div><span style="margin-left:auto;color:#2563eb;font-size:.75rem;font-weight:800">ANALYZED ✓</span></div>
            </div>""",
            unsafe_allow_html=True,
        )

    st.markdown(
        """<section class="lp-section lp-section-soft" aria-label="Platform highlights">
            <div class="lp-stats">
                <article class="lp-stat"><div class="lp-stat-icon">◷</div><b>5-Minute</b><span>AI interview sessions</span></article>
                <article class="lp-stat"><div class="lp-stat-icon">◫</div><b>2 Modes</b><span>Video or text practice</span></article>
                <article class="lp-stat"><div class="lp-stat-icon">▤</div><b>Resume-Based</b><span>Questions shaped by your experience</span></article>
                <article class="lp-stat"><div class="lp-stat-icon">✦</div><b>Personalized</b><span>AI feedback for your next steps</span></article>
            </div>
        </section>""",
        unsafe_allow_html=True,
    )

    feature_cards = "".join(
        f'<article class="lp-feature"><div class="lp-feature-icon">{icon}</div><h3>{title}</h3><p>{description}</p></article>'
        for icon, title, description in _FEATURES
    )
    st.markdown(
        f"""<section class="lp-section" id="features">
            <div class="lp-section-head"><span class="lp-kicker">Practice with purpose</span><h2>Everything You Need to Ace Your Interview</h2><p>One focused place to prepare, practice, and turn useful feedback into your next opportunity.</p></div>
            <div class="lp-grid">{feature_cards}</div>
        </section>""",
        unsafe_allow_html=True,
    )

    step_cards = "".join(
        f'<article class="lp-step"><span class="lp-step-num">{number}</span><h3>{title}</h3><p>{description}</p></article>'
        for number, title, description in _STEPS
    )
    st.markdown(
        f"""<section class="lp-section lp-section-soft" id="how-it-works">
            <div class="lp-section-head"><span class="lp-kicker">A clear path forward</span><h2>Your Journey to Interview Success</h2><p>From your first details to a practical growth plan, every step is designed to help you make progress.</p></div>
            <div class="lp-steps">{step_cards}</div>
        </section>""",
        unsafe_allow_html=True,
    )

    st.markdown(
        """<section class="lp-section" id="modes">
            <div class="lp-section-head"><span class="lp-kicker">Choose your style</span><h2>Practice the Way You Prefer</h2><p>Choose the interview experience that fits your setup and comfort level.</p></div>
            <div class="lp-mode-grid">
                <article class="lp-mode"><div class="lp-mode-icon">◉</div><h3>Video Interview</h3><p>Simulate a real interview experience, practice speaking your answers, and engage with the existing video interview functionality.</p><ul><li>Speak your answers</li><li>Live interview experience</li><li>Transcript-based feedback</li></ul></article>
                <article class="lp-mode text-mode"><div class="lp-mode-icon">⌨</div><h3>Text Interview</h3><p>Answer questions through a text interface and practice structuring thoughtful, clear responses at your own pace.</p><ul><li>Write your responses</li><li>Review before submitting</li><li>Accessible text format</li></ul></article>
            </div>
        </section>""",
        unsafe_allow_html=True,
    )

    st.markdown(
        """<section class="lp-section lp-section-soft" id="scorecard">
            <div class="lp-score-layout">
                <div class="lp-score-copy"><span class="lp-kicker">Feedback that moves you forward</span><h2>More Than Just a Score. A Complete Growth Plan.</h2><p>See what is working, where you can improve, and what to focus on next. Your existing interview flow turns practice into concrete, actionable feedback.</p>
                    <div class="lp-check"><i>✓</i><span>Feedback for every individual answer</span></div><div class="lp-check"><i>✓</i><span>Strengths, improvement areas, and skill gaps</span></div><div class="lp-check"><i>✓</i><span>A recommended project to build next</span></div>
                </div>
                <div class="lp-scorecard" aria-label="Illustrative sample scorecard, not actual interview results">
                    <div class="lp-score-top"><div><small>AI INTERVIEWER · SAMPLE PREVIEW</small><h3>Your practice scorecard</h3></div><span class="lp-sample-tag">ILLUSTRATIVE SAMPLE</span></div>
                    <div class="lp-score-content"><div class="lp-overall"><div class="lp-ring"><div>85<small>/ 100</small></div></div><span>Overall score</span></div>
                        <div class="lp-score-metrics">
                            <div class="lp-metric"><span>Answer quality</span><b>8.5 / 10</b><div class="lp-bar"><i style="width:85%"></i></div></div>
                            <div class="lp-metric"><span>Communication</span><b>8.0 / 10</b><div class="lp-bar"><i style="width:80%"></i></div></div>
                            <div class="lp-metric"><span>Technical skills</span><b>8.3 / 10</b><div class="lp-bar"><i style="width:83%"></i></div></div>
                        </div>
                    </div>
                    <div class="lp-feedback-grid">
                        <div class="lp-feedback"><b>✦ Strengths</b><span>Clear explanations<br>Relevant examples</span></div>
                        <div class="lp-feedback"><b>↗ Areas of Improvement</b><span>Add measurable outcomes<br>Structure answers concisely</span></div>
                        <div class="lp-feedback"><b>◎ Missing Skills</b><span>Example: deepen cloud deployment experience</span></div>
                        <div class="lp-feedback project"><b>⌁ Recommended Next Project</b><span>Build a small cloud-deployed API project to practice deployment workflows and document your decisions.</span></div>
                    </div>
                </div>
            </div>
        </section>""",
        unsafe_allow_html=True,
    )

    st.markdown(
        """<section class="lp-section" id="about">
            <div class="lp-about"><div class="lp-about-mark"><span>✦</span>Practice built around your next step</div><p>AI Interviewer is an interview preparation platform for students and job seekers. It combines your target role and resume with focused interview practice, then provides approximate, actionable guidance to help you keep improving—not a hiring decision.</p></div>
        </section>
        <section class="lp-final-cta" id="get-started"><h2>Your Dream Job Starts With One Practice Interview.</h2><p>Take the first step towards becoming interview-ready. Practice, learn, improve, and build confidence with your personal AI interviewer.</p><div class="lp-cta-note">A focused practice session. Personalized questions. Useful next steps.</div></section>""",
        unsafe_allow_html=True,
    )
    _, cta_center, _ = st.columns([1, 1.25, 1])
    with cta_center:
        st.button("Get Started Now  →", type="primary", use_container_width=True, on_click=_open_signup, key="landing_footer_start")

    st.markdown(
        """<footer class="lp-footer">
            <div class="lp-footer-about"><div class="lp-brand"><span class="lp-brand-mark">✦</span>AI Interviewer</div><p>Prepare with purpose. Practice with personalized AI interviews, and turn your feedback into a plan for growth.</p></div>
            <div><h4>Explore</h4><div class="lp-footer-links"><a href="#home">Home</a><a href="#features">Features</a><a href="#how-it-works">How It Works</a><a href="#about">About</a></div></div>
            <div><h4>Your practice</h4><div class="lp-footer-links"><a href="#modes">Interview Modes</a><a href="#scorecard">Scorecard Preview</a><a href="#get-started">Get Started</a></div></div>
            <div class="lp-copyright">© 2026 AI Interviewer. Practice guidance only—not a hiring decision.</div>
        </footer>""",
        unsafe_allow_html=True,
    )

    st.markdown(
        """<style>
        .stApp:has(.landing-page) a.lp-explore-button { display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:.65rem 1rem;border:1px solid #dbeafe;border-radius:12px;color:#1d4ed8;background:#fff;text-decoration:none;font-weight:700;transition:transform .2s ease,box-shadow .2s ease; }
        .stApp:has(.landing-page) a.lp-explore-button:hover { transform:translateY(-2px);box-shadow:0 10px 24px rgba(37,99,235,.15); }
        </style>""",
        unsafe_allow_html=True,
    )
