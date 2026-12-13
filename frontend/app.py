"""
frontend/app.py
Entrypoint & Top Navigation Router for the HRMS AI Resume Screening Platform.
"""

import os
import sys
import streamlit as st

# Map Streamlit Community Cloud secrets to environment variables used by the app.
try:
    if not os.getenv("GEMINI_API_KEY"):
        gemini_key = st.secrets.get("GEMINI_API_KEY")
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = str(gemini_key)
    if not os.getenv("GROQ_API_KEY"):
        groq_key = st.secrets.get("GROQ_API_KEY")
        if groq_key:
            os.environ["GROQ_API_KEY"] = str(groq_key)
except Exception:
    # Local .env files still work because each LLM module loads python-dotenv.
    pass

# Ensure project root and frontend directory are importable
FRONTEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(FRONTEND_DIR)
for path in (PROJECT_ROOT, FRONTEND_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

from ui_helpers import apply_theme_override, get_active_theme, init_session_state  # noqa: E402

st.set_page_config(
    page_title="ATS AI · Resume Screening",
    page_icon=":material/neurology:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_session_state()

# Top-positioned horizontal navbar via Streamlit multipage navigation
pages = [
    st.Page(
        "app_pages/home.py",
        title="Home",
        icon=":material/home:",
        default=True,
        help="Platform overview, animated ATS preview, and quick-launch controls.",
    ),
    st.Page(
        "app_pages/screener.py",
        title="Screen resumes",
        icon=":material/document_scanner:",
        help="Upload PDF resumes, enter a job description, and run batch ATS scoring.",
    ),
    st.Page(
        "app_pages/analytics.py",
        title="Analytics",
        icon=":material/analytics:",
        help="Score distributions, match tier breakdown, and recurring skill gaps.",
    ),
    st.Page(
        "app_pages/chat.py",
        title="Candidate chat",
        icon=":material/forum:",
        help="Ask the AI copilot questions about any screened candidate.",
    ),
]

current_page = st.navigation(pages, position="top")

# Visible White / Dark theme toggle bar aligned to the top right
THEME_LABELS = {
    "light": ":material/light_mode: White",
    "dark": ":material/dark_mode: Dark",
}

with st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
    selected_theme = st.segmented_control(
        "Appearance",
        options=["light", "dark"],
        default=st.session_state.theme_mode,
        format_func=lambda opt: THEME_LABELS[opt],
        selection_mode="single",
        required=True,
        key="top_theme_toggle",
        label_visibility="collapsed",
        help="Switch between White (Light) and Dark theme.",
    )
    if selected_theme in ("light", "dark") and selected_theme != st.session_state.theme_mode:
        st.session_state.theme_mode = selected_theme
        st.rerun()

apply_theme_override(get_active_theme())

# Keep sidebar clean for global app settings and session utilities only
with st.sidebar:
    st.header("Workspace settings", icon=":material/tune:")
    st.session_state.results_per_page = st.selectbox(
        "Results per page",
        options=[5, 10, 15, 20, 25],
        index=[5, 10, 15, 20, 25].index(st.session_state.results_per_page)
        if st.session_state.results_per_page in [5, 10, 15, 20, 25]
        else 1,
        help="Number of candidate cards displayed per page in Screen resumes.",
    )

    screened_count = len(st.session_state.get("results", []))
    st.metric("Screened in session", screened_count, border=True)

    if screened_count > 0:
        if st.button(
            "Reset session data",
            key="sidebar_reset_session",
            icon=":material/restart_alt:",
            width="stretch",
        ):
            st.session_state.results = []
            st.session_state.current_page = 1
            st.session_state.analysis_complete = False
            st.session_state.chat_context = None
            st.session_state.chat_history = []
            st.rerun()

    st.caption("Model: `gemini-3.5-flash-lite` (Gemini) · Groq fallback")

current_page.run()
