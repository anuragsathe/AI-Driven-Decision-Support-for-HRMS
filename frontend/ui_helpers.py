"""
frontend/ui_helpers.py
Shared UI tokens, theme helpers, session state initialization, and reusable Streamlit components.
"""

import streamlit as st
from services.chat_assistant import format_resume_context

SCORE_CONFIG = {
    "high": {
        "min": 80,
        "label": "Strong match",
        "badge_color": "green",
        "icon": ":material/verified:",
    },
    "medium": {
        "min": 60,
        "label": "Good match",
        "badge_color": "yellow",
        "icon": ":material/thumb_up:",
    },
    "low": {
        "min": 40,
        "label": "Fair match",
        "badge_color": "orange",
        "icon": ":material/pending:",
    },
    "very_low": {
        "min": 0,
        "label": "Not suitable",
        "badge_color": "red",
        "icon": ":material/cancel:",
    },
}


def init_session_state() -> None:
    """Initialize session state keys once per session."""
    detected_theme = st.context.theme.type if st.context.theme.type in ("light", "dark") else "dark"
    defaults = {
        "results": [],
        "current_page": 1,
        "results_per_page": 10,
        "job_description": "",
        "chat_context": None,
        "chat_history": [],
        "analysis_complete": False,
        "theme_mode": detected_theme,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_active_theme() -> str:
    """Return the active theme mode ('light' or 'dark')."""
    mode = st.session_state.get("theme_mode")
    if mode in ("light", "dark"):
        return mode
    ctx_type = st.context.theme.type
    return ctx_type if ctx_type in ("light", "dark") else "dark"


def apply_theme_override(active_theme: str) -> None:
    """Apply CSS surface overrides when the in-app toggle differs from Streamlit's base theme."""
    ctx_type = st.context.theme.type if st.context.theme.type in ("light", "dark") else "dark"
    if active_theme == ctx_type:
        return

    if active_theme == "light":
        bg = "#FFFFFF"
        sec_bg = "#F8FAFC"
        elevated = "#F1F5F9"
        text = "#0F172A"
        muted = "#475569"
        border = "#E2E8F0"
        sidebar_bg = "#F8FAFC"
        header_bg = "rgba(255, 255, 255, 0.92)"
    else:
        bg = "#070B14"
        sec_bg = "#0F172A"
        elevated = "#111827"
        text = "#F1F5F9"
        muted = "#94A3B8"
        border = "#1E293B"
        sidebar_bg = "#0B1120"
        header_bg = "rgba(7, 11, 20, 0.92)"

    st.html(
        f"""
        <style>
          [data-testid="stAppViewContainer"],
          [data-testid="stMain"],
          [data-testid="stBottom"],
          [data-testid="stBottomBlockContainer"] {{
            background-color: {bg} !important;
            color: {text} !important;
          }}
          [data-testid="stHeader"] {{
            background-color: {header_bg} !important;
            border-bottom: 1px solid {border} !important;
            color: {text} !important;
          }}
          [data-testid="stHeader"] a,
          [data-testid="stHeader"] button,
          [data-testid="stHeader"] span {{
            color: {text} !important;
          }}
          [data-testid="stSidebar"] {{
            background-color: {sidebar_bg} !important;
            border-right: 1px solid {border} !important;
            color: {text} !important;
          }}
          [data-testid="stSidebar"] h1,
          [data-testid="stSidebar"] h2,
          [data-testid="stSidebar"] h3,
          [data-testid="stSidebar"] p,
          [data-testid="stSidebar"] label {{
            color: {text} !important;
          }}
          [data-testid="stMain"] h1,
          [data-testid="stMain"] h2,
          [data-testid="stMain"] h3,
          [data-testid="stMain"] h4,
          [data-testid="stMarkdownContainer"] p,
          [data-testid="stMarkdownContainer"] li,
          [data-testid="stWidgetLabel"] p {{
            color: {text} !important;
          }}
          [data-testid="stCaptionContainer"] p {{
            color: {muted} !important;
          }}
          [data-testid="stVerticalBlockBorderWrapper"] {{
            border-color: {border} !important;
          }}
          [data-testid="stMetric"] {{
            background-color: {sec_bg} !important;
            border-color: {border} !important;
          }}
          [data-testid="stMetricLabel"] p {{
            color: {muted} !important;
          }}
          [data-testid="stMetricValue"] div {{
            color: {text} !important;
          }}
          [data-testid="stExpander"] {{
            background-color: {sec_bg} !important;
            border-color: {border} !important;
          }}
          [data-testid="stExpander"] summary p {{
            color: {text} !important;
          }}
          [data-testid="stFileUploaderDropzone"] {{
            background-color: {sec_bg} !important;
            border-color: {border} !important;
            color: {text} !important;
          }}
          textarea,
          input,
          [data-baseweb="input"] > div,
          [data-baseweb="textarea"] > div,
          [data-baseweb="select"] > div {{
            background-color: {sec_bg} !important;
            color: {text} !important;
            border-color: {border} !important;
          }}
          [data-testid="stChatInput"] > div {{
            background-color: {sec_bg} !important;
            border-color: {border} !important;
          }}
          button[kind="secondary"],
          button[data-testid="stBaseButton-secondary"] {{
            background-color: {elevated} !important;
            color: {text} !important;
            border-color: {border} !important;
          }}
          button[kind="primary"] p,
          button[kind="primary"] span,
          button[data-testid="stBaseButton-primary"] p,
          button[data-testid="stBaseButton-primary"] span {{
            color: #ffffff !important;
          }}
        </style>
        """
    )


def get_score_category(score: int) -> dict:
    """Return styling metadata for a given ATS score."""
    for tier in ("high", "medium", "low", "very_low"):
        if score >= SCORE_CONFIG[tier]["min"]:
            return SCORE_CONFIG[tier]
    return SCORE_CONFIG["very_low"]


def render_score_badge(score: int) -> None:
    """Render a native Streamlit status badge for an ATS score."""
    cfg = get_score_category(score)
    st.badge(
        f"{score}/100 · {cfg['label']}",
        icon=cfg["icon"],
        color=cfg["badge_color"],
    )


def render_result_card(result: dict, rank: int, chat_page_path: str = "app_pages/chat.py") -> None:
    """Render a ranked candidate screening card using native bordered containers."""
    score = int(result.get("ats_score", 0) or 0)
    candidate_name = result.get("candidate_name", "Unknown")
    filename = result.get("filename", "Unknown")

    with st.container(border=True):
        col_title, col_score, col_action = st.columns(
            [2.4, 1.2, 0.9],
            gap="medium",
            vertical_alignment="center",
        )

        with col_title:
            st.markdown(f"### :blue[#{rank}] {candidate_name}")
            st.caption(f":material/description: {filename}")

        with col_score:
            render_score_badge(score)

        with col_action:
            if st.button(
                "Chat",
                key=f"chat_candidate_{rank}_{filename}",
                icon=":material/chat:",
                width="stretch",
                type="secondary",
            ):
                st.session_state.chat_context = format_resume_context(
                    result,
                    result.get("resume_text", ""),
                    st.session_state.job_description,
                )
                st.session_state.chat_history = []
                st.switch_page(chat_page_path)

        m_col1, m_col2, m_col3 = st.columns(3, gap="medium")
        with m_col1:
            exp = result.get("experience_years", "N/A")
            exp_display = f"{exp} years" if exp not in ("N/A", None, "") else "N/A"
            st.metric("Experience", exp_display, border=True, height="stretch")
        with m_col2:
            edu = result.get("education", "N/A") or "N/A"
            st.metric("Education", str(edu), border=True, height="stretch")
        with m_col3:
            rec = result.get("recommendation", "N/A") or "N/A"
            st.metric("Recommendation", str(rec), border=True, height="stretch")

        with st.expander("Detailed analysis", icon=":material/analytics:", expanded=False):
            col_matched, col_missing = st.columns(2, gap="large")

            with col_matched:
                st.markdown("**Matched skills**")
                matched = result.get("matched_skills", []) or []
                if matched:
                    badges = " ".join(f":blue-badge[{skill}]" for skill in matched)
                    st.markdown(badges)
                else:
                    st.caption("No matched skills extracted.")

            with col_missing:
                st.markdown("**Missing skills**")
                missing = result.get("missing_skills", []) or []
                if missing:
                    badges = " ".join(f":red-badge[{skill}]" for skill in missing)
                    st.markdown(badges)
                else:
                    st.caption("All required skills are present.")

            st.markdown("**Key strengths**")
            strengths = result.get("key_strengths", []) or []
            if strengths:
                for strength in strengths:
                    st.markdown(f"- {strength}")
            else:
                st.caption("No key strengths recorded.")

            st.markdown("**Summary**")
            st.write(result.get("summary", "No summary available."))


def render_footer() -> None:
    """Render a subtle application footer."""
    st.space("large")
    st.caption(
        "ATS AI Resume Screening Platform · Powered by Gemini (`gemini-3.5-flash-lite`) with Groq fallback",
        text_alignment="center",
    )
