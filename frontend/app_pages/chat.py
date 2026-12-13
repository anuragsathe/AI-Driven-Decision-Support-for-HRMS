"""
frontend/app_pages/chat.py
Candidate-grounded AI recruiter copilot.
"""

import streamlit as st

from services.chat_assistant import (
    format_resume_context,
    get_chatbot_response,
    get_suggested_questions,
)
from ui_helpers import render_footer, render_score_badge

st.title("Candidate copilot", icon=":material/forum:")
st.caption("Ask interview, experience, or skill-gap questions grounded strictly in a candidate's resume.")

results = st.session_state.get("results", [])

if not results and not st.session_state.get("chat_context"):
    with st.container(border=True):
        st.subheader("Select a candidate after screening", icon=":material/person_search:")
        st.write("Screen one or more resumes first, then pick any candidate here or click Chat on their result card.")
        if st.button(
            "Go to resume screener",
            key="chat_empty_cta",
            icon=":material/document_scanner:",
            type="primary",
        ):
            st.switch_page("app_pages/screener.py")
    render_footer()
    st.stop()

# Allow switching seamlessly between screened candidates
if results:
    option_labels = [
        f"#{idx} · {r.get('candidate_name', 'Unknown')} ({r.get('ats_score', 0)}/100) — {r.get('filename', '')}"
        for idx, r in enumerate(results, 1)
    ]

    current_ctx = st.session_state.get("chat_context")
    default_idx = 0
    if current_ctx:
        for idx, r in enumerate(results):
            if (
                r.get("candidate_name") == current_ctx.get("candidate_name")
                and r.get("filename") == current_ctx.get("filename")
            ):
                default_idx = idx
                break

    col_sel, col_clear = st.columns([3, 1], gap="medium", vertical_alignment="bottom")
    with col_sel:
        selected_label = st.selectbox(
            "Active candidate",
            options=option_labels,
            index=default_idx,
            key="chat_candidate_selector",
        )
        selected_idx = option_labels.index(selected_label)
        selected_result = results[selected_idx]

        if (
            not current_ctx
            or current_ctx.get("candidate_name") != selected_result.get("candidate_name")
            or current_ctx.get("filename") != selected_result.get("filename")
        ):
            st.session_state.chat_context = format_resume_context(
                selected_result,
                selected_result.get("resume_text", ""),
                st.session_state.job_description,
            )
            st.session_state.chat_history = []
            st.rerun()

    with col_clear:
        if st.button(
            "Clear conversation",
            key="chat_clear_btn",
            icon=":material/refresh:",
            width="stretch",
        ):
            st.session_state.chat_history = []
            st.rerun()

ctx = st.session_state.chat_context

with st.container(border=True):
    info_col1, info_col2, info_col3 = st.columns([2, 1, 1], gap="medium", vertical_alignment="center")
    with info_col1:
        st.markdown(f"### {ctx.get('candidate_name', 'Unknown')}")
        st.caption(f":material/description: {ctx.get('filename', 'Unknown')}")
    with info_col2:
        render_score_badge(int(ctx.get("ats_score", 0) or 0))
    with info_col3:
        exp = ctx.get("experience_years", "N/A")
        st.metric("Experience", f"{exp} yrs" if exp not in ("N/A", None, "") else "N/A")

# Render message history
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["message"])

# Suggested prompts when starting fresh
if not st.session_state.chat_history:
    st.space("small")
    st.markdown("**Suggested questions**")
    suggestions = get_suggested_questions()[:6]
    with st.grid(2, gap="small"):
        for idx, suggestion in enumerate(suggestions):
            if st.button(
                suggestion,
                key=f"chat_suggest_{idx}",
                icon=":material/auto_awesome:",
                width="stretch",
            ):
                st.session_state.chat_history.append({"role": "user", "message": suggestion})
                with st.spinner("Generating response..."):
                    reply = get_chatbot_response(
                        suggestion,
                        ctx,
                        st.session_state.chat_history,
                    )
                if reply.get("success"):
                    st.session_state.chat_history.append(
                        {"role": "assistant", "message": reply["answer"]}
                    )
                else:
                    st.session_state.chat_history.append(
                        {
                            "role": "assistant",
                            "message": f"Error: {reply.get('error', 'Unknown error')}",
                        }
                    )
                st.rerun()

user_question = st.chat_input("Ask anything about this candidate's resume...")

if user_question:
    with st.chat_message("user"):
        st.markdown(user_question)
    st.session_state.chat_history.append({"role": "user", "message": user_question})

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = get_chatbot_response(
                user_question,
                ctx,
                st.session_state.chat_history,
            )
            if reply.get("success"):
                st.markdown(reply["answer"])
                st.session_state.chat_history.append(
                    {"role": "assistant", "message": reply["answer"]}
                )
            else:
                error_msg = f"Error: {reply.get('error', 'Unknown error')}"
                st.error(error_msg, icon=":material/error:")
                st.session_state.chat_history.append(
                    {"role": "assistant", "message": error_msg}
                )
    st.rerun()

render_footer()
