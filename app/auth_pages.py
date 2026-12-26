"""Streamlit login and account creation screens."""

import httpx
import streamlit as st
from app.config import API_BASE_URL

AUTH_API_URL = f"{API_BASE_URL}/auth"

_AUTH_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
.stApp:has(.auth-page) { background:#f8fafc; color:#1e293b; color-scheme:light; }
.stApp:has(.auth-page) .block-container { max-width:1120px;padding:1.6rem clamp(1rem,4vw,3rem) 3rem; }
.stApp:has(.auth-page) [data-testid="stHeader"] { background:rgba(248,250,252,.94); color:#1e293b; }
.stApp:has(.auth-page) .stMarkdown { font-family:'DM Sans',sans-serif; color:#1e293b; }
.stApp:has(.auth-page) h1,.stApp:has(.auth-page) h2,.stApp:has(.auth-page) h3 { color:#0f172a; font-family:'Manrope','DM Sans',sans-serif;letter-spacing:-.035em; }
.stApp:has(.auth-page) [data-testid="stForm"] { border:0; padding:0; background:transparent; }
.stApp:has(.auth-page) [data-testid="stWidgetLabel"],
.stApp:has(.auth-page) [data-testid="stWidgetLabel"] p,
.stApp:has(.auth-page) [data-testid="stWidgetLabel"] label,
.stApp:has(.auth-page) label { color:#334155!important; font-weight:600; font-size:.9rem; }
.stApp:has(.auth-page) [data-testid="stTooltipIcon"] button,
.stApp:has(.auth-page) [data-testid="stTooltipIcon"] svg { color:#64748b!important; fill:#64748b!important; }
.stApp:has(.auth-page) [data-testid="stTextInput"] [data-baseweb="input"],
.stApp:has(.auth-page) [data-testid="stTextInput"] [data-baseweb="base-input"] {
    background:#fff!important; border-color:#cbd5e1!important; border-radius:11px!important; color:#1e293b!important;
}
.stApp:has(.auth-page) [data-testid="stTextInput"] [data-baseweb="input"]:focus-within {
    border-color:#2563eb!important; box-shadow:0 0 0 3px #dbeafe!important;
}
.stApp:has(.auth-page) [data-testid="stTextInput"] input {
    height:2.95rem; border-radius:11px; background:#fff!important; color:#0f172a!important; caret-color:#1d4ed8!important;
    -webkit-text-fill-color:#0f172a!important;
}
.stApp:has(.auth-page) [data-testid="stTextInput"] input::placeholder {
    color:#64748b!important; -webkit-text-fill-color:#64748b!important; opacity:1!important;
}
.stApp:has(.auth-page) [data-testid="stTextInput"] button {
    background:transparent!important; color:#475569!important; border:0!important; box-shadow:none!important;
}
.stApp:has(.auth-page) [data-testid="stTextInput"] button:hover,
.stApp:has(.auth-page) [data-testid="stTextInput"] button:focus {
    background:#eff6ff!important; color:#1d4ed8!important;
}
.stApp:has(.auth-page) [data-testid="stTextInput"] button svg { fill:currentColor!important; }
.stApp:has(.auth-page) [data-testid="stButton"] button,
.stApp:has(.auth-page) [data-testid="stFormSubmitButton"] button {
    min-height:45px; border:1px solid #bfdbfe!important; border-radius:11px!important;
    background:#fff!important; color:#1d4ed8!important; font-weight:700;
    transition:transform .2s ease,box-shadow .2s ease,background-color .2s ease,border-color .2s ease;
}
.stApp:has(.auth-page) [data-testid="stButton"] button:hover,
.stApp:has(.auth-page) [data-testid="stFormSubmitButton"] button:hover,
.stApp:has(.auth-page) [data-testid="stButton"] button:focus-visible,
.stApp:has(.auth-page) [data-testid="stFormSubmitButton"] button:focus-visible {
    background:#eff6ff!important; color:#1e40af!important; border-color:#60a5fa!important;
    transform:translateY(-1px); box-shadow:0 9px 20px #2563eb1c!important; outline:none;
}
.stApp:has(.auth-page) [data-testid="stButton"] button:active,
.stApp:has(.auth-page) [data-testid="stFormSubmitButton"] button:active {
    background:#dbeafe!important; color:#1e3a8a!important; border-color:#3b82f6!important;
}
.stApp:has(.auth-page) [data-testid="stButton"] button[kind*="primary"],
.stApp:has(.auth-page) [data-testid="stFormSubmitButton"] button[kind*="primary"],
.stApp:has(.auth-page) button[data-testid*="primary"] {
    color:#fff!important; background:linear-gradient(135deg,#2563eb,#1d4ed8)!important;
    border:1px solid #1d4ed8!important; box-shadow:0 8px 18px #2563eb30;
}
.stApp:has(.auth-page) [data-testid="stButton"] button[kind*="primary"]:hover,
.stApp:has(.auth-page) [data-testid="stFormSubmitButton"] button[kind*="primary"]:hover,
.stApp:has(.auth-page) button[data-testid*="primary"]:hover,
.stApp:has(.auth-page) [data-testid="stButton"] button[kind*="primary"]:focus-visible,
.stApp:has(.auth-page) [data-testid="stFormSubmitButton"] button[kind*="primary"]:focus-visible {
    color:#fff!important; background:linear-gradient(135deg,#1d4ed8,#1e40af)!important;
    border-color:#1e40af!important; box-shadow:0 10px 22px #1d4ed840!important;
}
.stApp:has(.auth-page) [data-testid="stButton"] button[kind*="primary"]:active,
.stApp:has(.auth-page) [data-testid="stFormSubmitButton"] button[kind*="primary"]:active {
    color:#fff!important; background:#1e3a8a!important; border-color:#1e3a8a!important;
}
.stApp:has(.auth-page) [data-testid="stButton"] button p,
.stApp:has(.auth-page) [data-testid="stFormSubmitButton"] button p { color:inherit!important; }
.stApp:has(.auth-page) [data-testid="stVerticalBlockBorderWrapper"] { border:1px solid #e2e8f0;border-radius:22px;background:#fff;box-shadow:0 24px 65px #0f172a10;padding:1.25rem 1.5rem; }
.auth-page { height:0;overflow:hidden; }
.auth-brand { display:flex;align-items:center;gap:.65rem;color:#0f172a;font:800 1.03rem 'Manrope',sans-serif; }
.auth-brand-mark { display:grid;place-items:center;width:38px;height:38px;border-radius:12px;color:white;background:linear-gradient(145deg,#3b82f6,#1d4ed8);box-shadow:0 8px 18px #2563eb30;font-size:1.05rem; }
.auth-layout { display:grid;grid-template-columns:1.02fr .98fr;gap:3.6rem;align-items:center;max-width:1000px;margin:3.1rem auto 1rem; }
.auth-story { padding:1.1rem 0; }
.auth-eyebrow { display:inline-block;border:1px solid #dbeafe;border-radius:999px;padding:.42rem .75rem;background:#eff6ff;color:#1d4ed8;font-size:.73rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase; }
.auth-story h1 { max-width:500px;margin:1.1rem 0 .85rem;color:#0f172a;font:800 clamp(2.1rem,4vw,3.15rem)/1.13 'Manrope',sans-serif;letter-spacing:-.05em; }
.auth-story h1 span { color:#2563eb; }
.auth-story > p { max-width:480px;color:#475569;font-size:.98rem;line-height:1.75; }
.auth-perks { display:grid;gap:.8rem;margin-top:1.7rem; }
.auth-perk { display:flex;align-items:center;gap:.75rem;color:#334155;font-size:.84rem;font-weight:600; }
.auth-perk i { display:grid;place-items:center;flex:0 0 31px;width:31px;height:31px;border-radius:10px;background:#dbeafe;color:#1d4ed8;font-style:normal; }
.auth-card { margin-bottom:.9rem; }
.auth-card h2 { margin:0 0 .35rem;color:#0f172a;font:800 1.55rem 'Manrope',sans-serif; }
.auth-card > p { margin:0 0 1.35rem;color:#475569;font-size:.86rem; }
.auth-secure { display:flex;align-items:center;gap:.5rem;margin-top:.9rem;color:#64748b;font-size:.74rem; }
.auth-switch { margin-top:1rem;padding-top:1rem;border-top:1px solid #f1f5f9;color:#475569;font-size:.82rem;text-align:center; }
.auth-footnote { max-width:1000px;margin:2.5rem auto 0;padding-top:1rem;border-top:1px solid #e2e8f0;color:#64748b;font-size:.74rem;text-align:center; }
@media(max-width:760px) { .auth-layout { grid-template-columns:1fr;gap:1.2rem;margin:2rem auto 0; }.auth-story { padding:0; }.auth-story h1 { font-size:2.4rem; }.auth-perks { grid-template-columns:1fr 1fr; }.auth-card { padding:1.4rem; } }
@media(max-width:460px) { .auth-perks { grid-template-columns:1fr; } }
@media(prefers-reduced-motion:reduce) { * { transition:none!important; } }
</style>
"""


def _switch_view(view: str) -> None:
    st.session_state.app_view = view


def _enter_demo() -> None:
    st.session_state.demo_mode = True
    st.session_state.authenticated = False
    st.session_state.auth_token = None
    st.session_state.auth_user_id = None
    st.session_state.auth_user_name = None
    st.session_state.auth_user_email = None
    st.session_state.app_view = "interview"


def _request_auth(endpoint: str, payload: dict) -> tuple[dict | None, str | None]:
    try:
        response = httpx.post(f"{AUTH_API_URL}/{endpoint}", json=payload, timeout=65)
    except httpx.RequestError:
        return None, f"Could not reach the account service at {API_BASE_URL}. Check the backend and API_BASE_URL deployment setting."

    if response.is_error:
        try:
            detail = response.json().get("error", {}).get("message") or response.json().get("detail")
        except (ValueError, AttributeError):
            detail = None
        return None, detail or "We could not complete your request. Please check your details and try again."

    try:
        result = response.json()
    except ValueError:
        return None, "The account service returned an unexpected response. Please try again."
    if not isinstance(result, dict) or not {"id", "name", "email", "access_token"}.issubset(result):
        return None, "The account service returned an unexpected response. Please try again."
    return result, None


def _page_header() -> None:
    st.markdown(_AUTH_CSS, unsafe_allow_html=True)
    st.markdown('<div class="auth-page" aria-hidden="true"></div>', unsafe_allow_html=True)
    brand, home = st.columns([4, 1], vertical_alignment="center")
    with brand:
        st.markdown('<div class="auth-brand"><span class="auth-brand-mark">✦</span>AI Interviewer</div>', unsafe_allow_html=True)
    with home:
        st.button("← Home", use_container_width=True, on_click=_switch_view, args=("landing",), key="auth_home")


def _page_story(is_signup: bool) -> None:
    headline = "Prepare with purpose.<br><span>Show up with confidence.</span>" if is_signup else "Good to see you.<br><span>Ready to practice?</span>"
    intro = "Create your account to keep your practice experience connected and return to your interview preparation." if is_signup else "Sign in to continue your interview preparation and pick up where you left off."
    st.markdown(
        f"""<div class="auth-story"><span class="auth-eyebrow">Your interview practice, reimagined</span>
            <h1>{headline}</h1><p>{intro}</p><div class="auth-perks">
            <div class="auth-perk"><i>✦</i>Role-aware AI questions</div>
            <div class="auth-perk"><i>▤</i>Resume-informed practice</div>
            <div class="auth-perk"><i>↗</i>Useful, actionable feedback</div>
            <div class="auth-perk"><i>◫</i>Video or text interview mode</div>
            </div></div>""",
        unsafe_allow_html=True,
    )


def render_login_page() -> dict | None:
    """Render login. Return the authenticated account on successful submission."""
    _page_header()
    left, right = st.columns([1.02, .98], gap="large", vertical_alignment="center")
    with left:
        _page_story(is_signup=False)
    with right:
        with st.container(border=True):
            st.markdown('<div class="auth-card"><h2>Welcome back</h2><p>Enter your account details to continue.</p></div>', unsafe_allow_html=True)
            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("Email address", placeholder="you@example.com", max_chars=254, key="login_email")
                password = st.text_input("Password", type="password", max_chars=128, key="login_password")
                submitted = st.form_submit_button("Log in", type="primary", use_container_width=True)
            if submitted:
                clean_email = email.strip()
                if not clean_email or not password:
                    st.error("Enter both your email address and password.")
                else:
                    account, error = _request_auth("login", {"email": clean_email, "password": password})
                    if error:
                        st.error(error)
                    else:
                        return account
            st.markdown('<div class="auth-switch">New here? Create an account below.</div>', unsafe_allow_html=True)
            if st.button("Create an account", use_container_width=True, key="login_to_signup"):
                _switch_view("signup")
                st.rerun()
            st.button("✦  Try Demo — no account needed", use_container_width=True, on_click=_enter_demo, key="login_demo")
            st.markdown('<div class="auth-secure">▣&nbsp; Passwords are stored as secure one-way hashes.</div>', unsafe_allow_html=True)
    st.markdown('<div class="auth-footnote">Practice guidance only—not a hiring decision.</div>', unsafe_allow_html=True)
    return None


def render_signup_page() -> dict | None:
    """Render account creation. Return the new account after successful signup."""
    _page_header()
    left, right = st.columns([1.02, .98], gap="large", vertical_alignment="center")
    with left:
        _page_story(is_signup=True)
    with right:
        with st.container(border=True):
            st.markdown('<div class="auth-card"><h2>Create your account</h2><p>One account to keep your practice experience connected.</p></div>', unsafe_allow_html=True)
            with st.form("signup_form", clear_on_submit=False):
                name = st.text_input("Your name", placeholder="Alex Morgan", max_chars=100, key="signup_name")
                email = st.text_input("Email address", placeholder="you@example.com", max_chars=254, key="signup_email")
                password = st.text_input("Password", type="password", max_chars=128, help="Use at least 8 characters.", key="signup_password")
                confirm_password = st.text_input("Confirm password", type="password", max_chars=128, key="signup_confirm_password")
                submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
            if submitted:
                clean_name = name.strip()
                clean_email = email.strip()
                if not clean_name or not clean_email or not password:
                    st.error("Complete all fields to create your account.")
                elif len(password) < 8:
                    st.error("Choose a password with at least 8 characters.")
                elif password != confirm_password:
                    st.error("The passwords do not match.")
                else:
                    account, error = _request_auth(
                        "signup",
                        {"name": clean_name, "email": clean_email, "password": password},
                    )
                    if error:
                        st.error(error)
                    else:
                        return account
            st.markdown('<div class="auth-switch">Already have an account?</div>', unsafe_allow_html=True)
            if st.button("Log in instead", use_container_width=True, key="signup_to_login"):
                _switch_view("login")
                st.rerun()
            st.button("✦  Try Demo — no account needed", use_container_width=True, on_click=_enter_demo, key="signup_demo")
    st.markdown('<div class="auth-footnote">By creating an account, you can begin interview practice. Resume processing still requires your explicit consent.</div>', unsafe_allow_html=True)
    return None
