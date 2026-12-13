"""
frontend/app_pages/analytics.py
Interactive recruitment analytics for screened candidates.
"""

from collections import Counter
import pandas as pd
import streamlit as st

from ui_helpers import get_active_theme, get_score_category, render_footer

st.title("Screening analytics", icon=":material/analytics:")
st.caption("Visualize ATS score distribution, shortlist tiers, and recurring skill gaps across candidates.")

results = st.session_state.get("results", [])

if not results:
    with st.container(border=True):
        st.subheader("No screening results yet", icon=":material/insights:")
        st.write("Run a batch resume screening first to populate score distributions, skill-gap charts, and candidate rankings.")
        if st.button(
            "Go to resume screener",
            key="analytics_empty_cta",
            icon=":material/document_scanner:",
            type="primary",
        ):
            st.switch_page("app_pages/screener.py")
    render_footer()
    st.stop()

total = len(results)
scores = [int(r.get("ats_score", 0) or 0) for r in results]
avg_score = sum(scores) / total
top_score = max(scores)
strong_matches = sum(1 for s in scores if s >= 80)

with st.grid(4, gap="medium"):
    st.metric("Screened candidates", total, border=True, height="stretch")
    st.metric("Average ATS score", f"{avg_score:.1f}", border=True, height="stretch")
    st.metric("Highest ATS score", f"{top_score}/100", border=True, height="stretch")
    st.metric("Strong matches (80+)", strong_matches, border=True, height="stretch")

st.space("small")

chart_col1, chart_col2 = st.columns([1.4, 1], gap="large")
active_theme = get_active_theme()
chart_text_color = "#0f172a" if active_theme == "light" else "#e2e8f0"
chart_axis_color = "#475569" if active_theme == "light" else "#94a3b8"
chart_split_color = "#e2e8f0" if active_theme == "light" else "#1e293b"

with chart_col1:
    with st.container(border=True, height="stretch"):
        st.subheader("Top candidate scores", icon=":material/bar_chart:")
        top_n = results[:12]
        score_df = pd.DataFrame(
            {
                "Candidate": [
                    f"{r.get('candidate_name', 'Unknown')} ({r.get('filename', '')[:12]})"
                    for r in reversed(top_n)
                ],
                "ATS Score": [int(r.get("ats_score", 0) or 0) for r in reversed(top_n)],
            }
        )
        st.echarts_chart(
            {
                "backgroundColor": "transparent",
                "tooltip": {"trigger": "axis"},
                "grid": {"left": "3%", "right": "6%", "bottom": "4%", "top": "6%", "containLabel": True},
                "dataset": {"source": score_df},
                "xAxis": {
                    "type": "value",
                    "min": 0,
                    "max": 100,
                    "axisLabel": {"color": chart_axis_color},
                    "splitLine": {"lineStyle": {"color": chart_split_color}},
                },
                "yAxis": {
                    "type": "category",
                    "axisLabel": {"color": chart_text_color},
                },
                "series": [
                    {
                        "type": "bar",
                        "encode": {"x": "ATS Score", "y": "Candidate"},
                        "itemStyle": {"borderRadius": [0, 6, 6, 0]},
                    }
                ],
            },
            height=340,
            alt="ATS scores ranked across top screened candidates",
        )

with chart_col2:
    with st.container(border=True, height="stretch"):
        st.subheader("Match tier distribution", icon=":material/donut_large:")
        tier_counts = Counter(get_score_category(s)["label"] for s in scores)
        pie_data = [{"name": label, "value": count} for label, count in tier_counts.items()]
        st.echarts_chart(
            {
                "backgroundColor": "transparent",
                "tooltip": {"trigger": "item"},
                "legend": {"bottom": 0, "textStyle": {"color": chart_text_color}},
                "series": [
                    {
                        "name": "Match tier",
                        "type": "pie",
                        "radius": ["46%", "72%"],
                        "center": ["50%", "44%"],
                        "avoidLabelOverlap": True,
                        "label": {"color": chart_text_color},
                        "itemStyle": {"borderRadius": 6},
                        "data": pie_data,
                    }
                ],
            },
            height=340,
            alt="Candidate counts across Strong, Good, Fair, and Not suitable match tiers",
        )

st.space("small")

skill_col1, skill_col2 = st.columns(2, gap="large")
matched_counter = Counter(
    skill.strip()
    for r in results
    for skill in (r.get("matched_skills", []) or [])
    if str(skill).strip()
)
missing_counter = Counter(
    skill.strip()
    for r in results
    for skill in (r.get("missing_skills", []) or [])
    if str(skill).strip()
)

with skill_col1:
    with st.container(border=True, height="stretch"):
        st.subheader("Most common matched skills", icon=":material/verified:")
        if matched_counter:
            top_matched = pd.DataFrame(
                matched_counter.most_common(10),
                columns=["Skill", "Candidates"],
            )
            st.dataframe(
                top_matched,
                hide_index=True,
                width="stretch",
                alt="Top matched skills ranked by frequency across candidates",
            )
        else:
            st.caption("No matched skills recorded yet.")

with skill_col2:
    with st.container(border=True, height="stretch"):
        st.subheader("Most common missing skills", icon=":material/warning:")
        if missing_counter:
            top_missing = pd.DataFrame(
                missing_counter.most_common(10),
                columns=["Skill", "Candidates"],
            )
            st.dataframe(
                top_missing,
                hide_index=True,
                width="stretch",
                alt="Most frequently missing skills across screened candidates",
            )
        else:
            st.caption("No missing skills recorded.")

st.space("small")
with st.container(border=True):
    st.subheader("Full candidate matrix", icon=":material/table_chart:")
    summary_df = pd.DataFrame(
        [
            {
                "Rank": idx,
                "Candidate": r.get("candidate_name", "Unknown"),
                "Score": int(r.get("ats_score", 0) or 0),
                "Recommendation": r.get("recommendation", "N/A"),
                "Experience (yrs)": r.get("experience_years", "N/A"),
                "Education": r.get("education", "N/A"),
                "File": r.get("filename", "Unknown"),
            }
            for idx, r in enumerate(results, 1)
        ]
    )
    st.dataframe(
        summary_df,
        hide_index=True,
        width="stretch",
        column_config={
            "Score": st.column_config.ProgressColumn(
                "ATS Score",
                min_value=0,
                max_value=100,
                format="%d",
            )
        },
        alt="Complete ranked table of all screened candidates with ATS scores and recommendations",
    )

render_footer()
