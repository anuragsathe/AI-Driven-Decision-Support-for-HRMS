"""
frontend/app_pages/screener.py
Batch PDF resume screening against a target job description.
"""

import math
from datetime import datetime
import pandas as pd
import streamlit as st

from services.resume_scanner import screen_multiple_resumes
from ui_helpers import render_footer, render_result_card

st.title("Resume screener", icon=":material/document_scanner:")
st.caption("Upload PDF resumes and compare them against your job description with weighted ATS scoring.")

col_jd, col_upload = st.columns(2, gap="large")

with col_jd:
    with st.container(border=True, height="stretch"):
        st.subheader("Job description", icon=":material/assignment:")
        job_description = st.text_area(
            "Job description",
            value=st.session_state.job_description,
            height=280,
            placeholder=(
                "Job Title: Senior Python Engineer\n\n"
                "Requirements:\n"
                "- 5+ years Python & FastAPI experience\n"
                "- LLM / RAG pipelines and PostgreSQL\n"
                "- Docker and cloud deployment"
            ),
            label_visibility="collapsed",
        )
        st.session_state.job_description = job_description

with col_upload:
    with st.container(border=True, height="stretch"):
        st.subheader("Upload resumes", icon=":material/upload_file:")
        uploaded_files = st.file_uploader(
            "Upload PDF resumes",
            type=["pdf"],
            accept_multiple_files=True,
            label_visibility="collapsed",
        )

        if uploaded_files:
            st.success(
                f"{len(uploaded_files)} PDF resume(s) staged for analysis.",
                icon=":material/check_circle:",
            )
            with st.expander("Selected files", icon=":material/folder_open:", expanded=False):
                for idx, file in enumerate(uploaded_files, 1):
                    st.caption(f"{idx}. {file.name}")

st.space("small")

_, col_btn, _ = st.columns([1, 1.4, 1])
with col_btn:
    analyze_clicked = st.button(
        "Analyze resumes",
        key="screener_analyze_btn",
        icon=":material/play_arrow:",
        type="primary",
        width="stretch",
    )

if analyze_clicked:
    if not job_description.strip():
        st.error("Please enter a job description before analyzing.", icon=":material/error:")
        st.stop()

    if not uploaded_files:
        st.error("Please upload at least one PDF resume.", icon=":material/error:")
        st.stop()

    st.session_state.current_page = 1

    with st.status(f"Screening {len(uploaded_files)} resume(s)...", expanded=True) as status:
        try:
            results = screen_multiple_resumes(uploaded_files, job_description)
            if results:
                st.session_state.results = results
                st.session_state.analysis_complete = True
                status.update(
                    label=f"Screening complete: {len(results)} of {len(uploaded_files)} resume(s) processed.",
                    state="complete",
                    expanded=False,
                )
                st.rerun()
            else:
                status.update(label="No resumes could be processed.", state="error", expanded=True)
                st.error(
                    "No resumes returned results. Verify your `.env` API key and ensure the PDFs contain selectable text.",
                    icon=":material/error:",
                )
        except Exception as exc:
            status.update(label="Screening failed.", state="error", expanded=True)
            st.error(f"Analysis failed: {exc}", icon=":material/error:")

# Results display
if st.session_state.results and st.session_state.analysis_complete:
    results = st.session_state.results
    total_results = len(results)
    per_page = st.session_state.results_per_page
    total_pages = max(1, math.ceil(total_results / per_page))

    st.space("medium")
    st.subheader("Ranked shortlist", icon=":material/leaderboard:")

    avg_score = sum(r.get("ats_score", 0) for r in results) / total_results
    strong_count = sum(1 for r in results if r.get("ats_score", 0) >= 80)
    good_count = sum(1 for r in results if 60 <= r.get("ats_score", 0) < 80)

    with st.grid(4, gap="medium"):
        st.metric("Total screened", total_results, border=True, height="stretch")
        st.metric("Average score", f"{avg_score:.1f}", border=True, height="stretch")
        st.metric("Strong matches (80+)", strong_count, border=True, height="stretch")
        st.metric("Good matches (60–79)", good_count, border=True, height="stretch")

    st.space("small")

    cards_slot = st.container()
    if total_pages > 1:
        with st.container(horizontal_alignment="right"):
            page = st.pagination(
                num_pages=total_pages,
                default=min(st.session_state.current_page, total_pages),
                key="results_pagination",
            )
            st.session_state.current_page = page
    else:
        page = 1

    start_idx = (page - 1) * per_page
    end_idx = min(start_idx + per_page, total_results)

    with cards_slot:
        for rank in range(start_idx, end_idx):
            render_result_card(results[rank], rank + 1)

    st.space("small")
    with st.container(border=True):
        st.subheader("Export & manage results", icon=":material/download:")
        df_rows = [
            {
                "Rank": rank,
                "Name": r.get("candidate_name", "Unknown"),
                "Score": r.get("ats_score", 0),
                "Experience": r.get("experience_years", "N/A"),
                "Education": r.get("education", "N/A"),
                "Matched Skills": ", ".join(r.get("matched_skills", []) or []),
                "Missing Skills": ", ".join(r.get("missing_skills", []) or []),
                "Recommendation": r.get("recommendation", "N/A"),
                "File": r.get("filename", "Unknown"),
            }
            for rank, r in enumerate(results, 1)
        ]
        csv_data = pd.DataFrame(df_rows).to_csv(index=False)

        exp_col1, exp_col2 = st.columns([2, 1], gap="medium")
        with exp_col1:
            st.download_button(
                "Download CSV report",
                data=csv_data,
                file_name=f"ats_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                icon=":material/download:",
                width="stretch",
            )
        with exp_col2:
            if st.button(
                "Clear results",
                key="screener_clear_results",
                icon=":material/delete_sweep:",
                width="stretch",
            ):
                st.session_state.results = []
                st.session_state.current_page = 1
                st.session_state.analysis_complete = False
                st.session_state.chat_context = None
                st.session_state.chat_history = []
                st.rerun()

render_footer()
