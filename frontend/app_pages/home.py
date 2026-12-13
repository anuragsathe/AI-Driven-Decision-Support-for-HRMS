"""
frontend/app_pages/home.py
Animated executive homepage supporting both White (Light) and Dark themes.
"""

import streamlit as st
from ui_helpers import get_active_theme, render_footer


def get_theme_tokens(theme: str) -> dict:
    """Return surface, text, and accent tokens for light or dark mode."""
    if theme == "light":
        return {
            "hero_bg": (
                "radial-gradient(circle at 12% 18%, rgba(14, 165, 233, 0.14), transparent 46%),"
                "radial-gradient(circle at 88% 82%, rgba(16, 185, 129, 0.10), transparent 44%),"
                "linear-gradient(145deg, #ffffff 0%, #f8fafc 58%, #f0f9ff 100%)"
            ),
            "hero_border": "rgba(14, 165, 233, 0.24)",
            "hero_shadow": "0 20px 50px rgba(15, 23, 42, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.9)",
            "grid_line": "rgba(15, 23, 42, 0.045)",
            "pill_bg": "rgba(255, 255, 255, 0.92)",
            "pill_border": "rgba(2, 132, 199, 0.28)",
            "pill_text": "#0369a1",
            "title_grad": "linear-gradient(95deg, #0f172a 0%, #0369a1 45%, #0284c7 72%, #059669 100%)",
            "sub_text": "#475569",
            "stat_bg": "rgba(255, 255, 255, 0.88)",
            "stat_border": "rgba(203, 213, 225, 0.8)",
            "stat_val": "#0f172a",
            "stat_lbl": "#64748b",
            "card_bg": "rgba(255, 255, 255, 0.95)",
            "card_border": "rgba(2, 132, 199, 0.24)",
            "card_shadow": "0 18px 40px rgba(15, 23, 42, 0.10), 0 0 28px rgba(14, 165, 233, 0.06)",
            "card_divider": "rgba(203, 213, 225, 0.7)",
            "doc_name": "#0f172a",
            "doc_role": "#64748b",
            "ring_track": "rgba(148, 163, 184, 0.28)",
            "ring_score": "#0f172a",
            "ring_sub": "#0284c7",
            "bar_bg": "rgba(148, 163, 184, 0.22)",
            "chip_bg": "#f8fafc",
            "chip_border": "rgba(14, 165, 233, 0.28)",
            "chip_text": "#334155",
            "chip_active_bg": "#e0f2fe",
            "chip_active_text": "#0369a1",
            "footer_ok": "#059669",
            "pipe_heading": "#0f172a",
            "pipe_sub": "#64748b",
            "pipe_track": "rgba(226, 232, 240, 0.95)",
            "step_bg": "#ffffff",
            "step_border": "#e2e8f0",
            "step_shadow": "0 12px 26px rgba(15, 23, 42, 0.07), 0 0 20px rgba(14, 165, 233, 0.06)",
            "step_num_bg": "rgba(2, 132, 199, 0.09)",
            "step_num_text": "#0369a1",
            "step_title": "#0f172a",
            "step_desc": "#475569",
        }

    return {
        "hero_bg": (
            "radial-gradient(circle at 12% 18%, rgba(14, 165, 233, 0.14), transparent 46%),"
            "radial-gradient(circle at 88% 82%, rgba(16, 185, 129, 0.12), transparent 44%),"
            "linear-gradient(145deg, #0b1222 0%, #090e1a 55%, #0d1526 100%)"
        ),
        "hero_border": "rgba(56, 189, 248, 0.22)",
        "hero_shadow": "0 24px 60px rgba(2, 6, 23, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.08)",
        "grid_line": "rgba(148, 163, 184, 0.045)",
        "pill_bg": "rgba(15, 23, 42, 0.85)",
        "pill_border": "rgba(56, 189, 248, 0.3)",
        "pill_text": "#bae6fd",
        "title_grad": "linear-gradient(95deg, #f8fafc 0%, #bae6fd 42%, #38bdf8 70%, #a7f3d0 100%)",
        "sub_text": "#cbd5e1",
        "stat_bg": "rgba(15, 23, 42, 0.78)",
        "stat_border": "rgba(148, 163, 184, 0.16)",
        "stat_val": "#f8fafc",
        "stat_lbl": "#94a3b8",
        "card_bg": "rgba(15, 23, 42, 0.88)",
        "card_border": "rgba(56, 189, 248, 0.28)",
        "card_shadow": "0 20px 44px rgba(2, 6, 23, 0.6), 0 0 36px rgba(14, 165, 233, 0.08)",
        "card_divider": "rgba(148, 163, 184, 0.14)",
        "doc_name": "#f8fafc",
        "doc_role": "#94a3b8",
        "ring_track": "rgba(148, 163, 184, 0.18)",
        "ring_score": "#f8fafc",
        "ring_sub": "#38bdf8",
        "bar_bg": "rgba(148, 163, 184, 0.14)",
        "chip_bg": "rgba(15, 23, 42, 0.85)",
        "chip_border": "rgba(56, 189, 248, 0.22)",
        "chip_text": "#cbd5e1",
        "chip_active_bg": "rgba(14, 165, 233, 0.16)",
        "chip_active_text": "#e0f2fe",
        "footer_ok": "#a7f3d0",
        "pipe_heading": "#f1f5f9",
        "pipe_sub": "#94a3b8",
        "pipe_track": "rgba(30, 41, 59, 0.9)",
        "step_bg": "rgba(15, 23, 42, 0.78)",
        "step_border": "rgba(30, 41, 59, 0.95)",
        "step_shadow": "0 14px 30px rgba(2, 6, 23, 0.45), 0 0 24px rgba(14, 165, 233, 0.08)",
        "step_num_bg": "rgba(14, 165, 233, 0.12)",
        "step_num_text": "#38bdf8",
        "step_title": "#f8fafc",
        "step_desc": "#94a3b8",
    }


def build_hero_html(t: dict) -> str:
    return f"""
<style>
  @keyframes orbFloatA {{
    0%, 100% {{ transform: translate3d(0, 0, 0) scale(1); }}
    50% {{ transform: translate3d(28px, -18px, 0) scale(1.08); }}
  }}
  @keyframes orbFloatB {{
    0%, 100% {{ transform: translate3d(0, 0, 0) scale(1); }}
    50% {{ transform: translate3d(-24px, 20px, 0) scale(1.06); }}
  }}
  @keyframes fadeUp {{
    from {{ opacity: 0; transform: translate3d(0, 18px, 0); }}
    to {{ opacity: 1; transform: translate3d(0, 0, 0); }}
  }}
  @keyframes titleShimmer {{
    0% {{ background-position: 0% 50%; }}
    50% {{ background-position: 100% 50%; }}
    100% {{ background-position: 0% 50%; }}
  }}
  @keyframes pulseBeacon {{
    0% {{ box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }}
    70% {{ box-shadow: 0 0 0 8px rgba(16, 185, 129, 0); }}
    100% {{ box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }}
  }}
  @keyframes scanBeam {{
    0%, 100% {{ top: 14%; opacity: 0.25; }}
    15% {{ opacity: 0.95; }}
    50% {{ top: 82%; opacity: 0.95; }}
    85% {{ opacity: 0.95; }}
  }}
  @keyframes ringSweep {{
    0% {{ stroke-dashoffset: 251.2; }}
    35%, 85% {{ stroke-dashoffset: 20.1; }}
    100% {{ stroke-dashoffset: 251.2; }}
  }}
  @keyframes chipHighlight {{
    0%, 100% {{
      border-color: {t["chip_border"]};
      background: {t["chip_bg"]};
      color: {t["chip_text"]};
    }}
    40%, 65% {{
      border-color: rgba(14, 165, 233, 0.75);
      background: {t["chip_active_bg"]};
      color: {t["chip_active_text"]};
      box-shadow: 0 0 14px rgba(14, 165, 233, 0.2);
    }}
  }}
  @keyframes cardFloat {{
    0%, 100% {{ transform: translateY(0px); }}
    50% {{ transform: translateY(-5px); }}
  }}

  .ats-hero-shell {{
    position: relative;
    overflow: hidden;
    border-radius: 20px;
    border: 1px solid {t["hero_border"]};
    background: {t["hero_bg"]};
    padding: 2.75rem 2.5rem;
    box-shadow: {t["hero_shadow"]};
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  }}

  .ats-grid-overlay {{
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, {t["grid_line"]} 1px, transparent 1px),
      linear-gradient(to bottom, {t["grid_line"]} 1px, transparent 1px);
    background-size: 36px 36px;
    mask-image: radial-gradient(ellipse at center, black 45%, transparent 88%);
    pointer-events: none;
  }}

  .ats-orb-a {{
    position: absolute;
    top: -90px;
    left: -60px;
    width: 300px;
    height: 300px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(14, 165, 233, 0.24) 0%, transparent 70%);
    filter: blur(28px);
    animation: orbFloatA 11s ease-in-out infinite;
    pointer-events: none;
  }}

  .ats-orb-b {{
    position: absolute;
    bottom: -100px;
    right: -40px;
    width: 320px;
    height: 320px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(16, 185, 129, 0.18) 0%, transparent 70%);
    filter: blur(32px);
    animation: orbFloatB 13s ease-in-out infinite;
    pointer-events: none;
  }}

  .ats-hero-grid {{
    position: relative;
    z-index: 2;
    display: grid;
    grid-template-columns: 1.2fr 0.95fr;
    gap: 2.5rem;
    align-items: center;
  }}

  .ats-status-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.55rem;
    padding: 0.42rem 0.9rem;
    border-radius: 999px;
    background: {t["pill_bg"]};
    border: 1px solid {t["pill_border"]};
    color: {t["pill_text"]};
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    animation: fadeUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
  }}

  .ats-beacon {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10b981;
    animation: pulseBeacon 2.2s infinite;
  }}

  .ats-hero-title {{
    margin: 1.15rem 0 0.9rem 0;
    font-size: clamp(2rem, 3.3vw, 3rem);
    line-height: 1.1;
    font-weight: 800;
    letter-spacing: -0.03em;
    background: {t["title_grad"]};
    background-size: 200% auto;
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    animation:
      fadeUp 0.65s 0.08s cubic-bezier(0.22, 1, 0.36, 1) both,
      titleShimmer 8s ease infinite;
  }}

  .ats-hero-sub {{
    margin: 0 0 1.5rem 0;
    font-size: 1.04rem;
    line-height: 1.65;
    color: {t["sub_text"]};
    max-width: 56ch;
    animation: fadeUp 0.65s 0.16s cubic-bezier(0.22, 1, 0.36, 1) both;
  }}

  .ats-metric-strip {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.75rem;
    animation: fadeUp 0.65s 0.24s cubic-bezier(0.22, 1, 0.36, 1) both;
  }}

  .ats-mini-stat {{
    padding: 0.65rem 0.95rem;
    border-radius: 12px;
    background: {t["stat_bg"]};
    border: 1px solid {t["stat_border"]};
    backdrop-filter: blur(8px);
  }}

  .ats-mini-stat strong {{
    display: block;
    color: {t["stat_val"]};
    font-size: 0.95rem;
    font-weight: 700;
  }}

  .ats-mini-stat span {{
    display: block;
    color: {t["stat_lbl"]};
    font-size: 0.75rem;
    margin-top: 0.1rem;
  }}

  .ats-scanner-card {{
    position: relative;
    overflow: hidden;
    border-radius: 16px;
    background: {t["card_bg"]};
    border: 1px solid {t["card_border"]};
    padding: 1.35rem;
    box-shadow: {t["card_shadow"]};
    animation:
      fadeUp 0.75s 0.2s cubic-bezier(0.22, 1, 0.36, 1) both,
      cardFloat 6s ease-in-out infinite;
  }}

  .ats-scan-beam {{
    position: absolute;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, transparent, #0ea5e9, #10b981, #0ea5e9, transparent);
    box-shadow: 0 0 18px 3px rgba(14, 165, 233, 0.45);
    animation: scanBeam 4.4s ease-in-out infinite;
    z-index: 3;
    pointer-events: none;
  }}

  .ats-scanner-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 1rem;
    padding-bottom: 1rem;
    border-bottom: 1px solid {t["card_divider"]};
  }}

  .ats-doc-identity {{
    display: flex;
    align-items: center;
    gap: 0.75rem;
  }}

  .ats-avatar {{
    width: 40px;
    height: 40px;
    border-radius: 10px;
    background: linear-gradient(135deg, #0284c7, #10b981);
    color: #ffffff;
    font-weight: 700;
    font-size: 0.9rem;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}

  .ats-doc-name {{
    color: {t["doc_name"]};
    font-weight: 700;
    font-size: 0.95rem;
  }}

  .ats-doc-role {{
    color: {t["doc_role"]};
    font-size: 0.78rem;
  }}

  .ats-ring-wrap {{
    position: relative;
    width: 74px;
    height: 74px;
    flex-shrink: 0;
  }}

  .ats-ring-label {{
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    line-height: 1;
  }}

  .ats-ring-label strong {{
    color: {t["ring_score"]};
    font-size: 1.05rem;
    font-weight: 800;
  }}

  .ats-ring-label span {{
    color: {t["ring_sub"]};
    font-size: 0.62rem;
    font-weight: 600;
    margin-top: 2px;
  }}

  .ats-ring-progress {{
    animation: ringSweep 5.5s cubic-bezier(0.22, 1, 0.36, 1) infinite;
  }}

  .ats-doc-bars {{
    margin: 1rem 0;
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
  }}

  .ats-bar {{
    height: 8px;
    border-radius: 999px;
    background: {t["bar_bg"]};
  }}

  .ats-chips-label {{
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: {t["doc_role"]};
    margin-bottom: 0.5rem;
  }}

  .ats-chips {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
  }}

  .ats-chip {{
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.3rem 0.62rem;
    border-radius: 8px;
    border: 1px solid {t["chip_border"]};
    background: {t["chip_bg"]};
    color: {t["chip_text"]};
    animation: chipHighlight 4.4s ease-in-out infinite;
  }}

  .ats-chip:nth-child(2) {{ animation-delay: 0.35s; }}
  .ats-chip:nth-child(3) {{ animation-delay: 0.7s; }}
  .ats-chip:nth-child(4) {{ animation-delay: 1.05s; }}
  .ats-chip:nth-child(5) {{ animation-delay: 1.4s; }}

  .ats-scanner-footer {{
    margin-top: 1rem;
    padding-top: 0.85rem;
    border-top: 1px solid {t["card_divider"]};
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.76rem;
    color: {t["footer_ok"]};
    font-weight: 600;
  }}

  @media (max-width: 900px) {{
    .ats-hero-grid {{
      grid-template-columns: 1fr;
      gap: 1.75rem;
    }}
    .ats-hero-shell {{
      padding: 1.75rem 1.35rem;
    }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    .ats-orb-a, .ats-orb-b, .ats-beacon, .ats-hero-title,
    .ats-scanner-card, .ats-scan-beam, .ats-ring-progress,
    .ats-chip, .ats-status-pill, .ats-hero-sub, .ats-metric-strip {{
      animation: none !important;
    }}
  }}
</style>

<section class="ats-hero-shell" aria-label="ATS AI Resume Screening Overview">
  <div class="ats-grid-overlay"></div>
  <div class="ats-orb-a"></div>
  <div class="ats-orb-b"></div>

  <div class="ats-hero-grid">
    <div>
      <div class="ats-status-pill">
        <span class="ats-beacon"></span>
        <span>Gemini Inference · gemini-3.5-flash-lite</span>
      </div>

      <h1 class="ats-hero-title">
        Screen resumes faster with precision AI ranking
      </h1>

      <p class="ats-hero-sub">
        Evaluate batches of PDF resumes against any job description, extract verified
        skills and experience gaps, and interrogate top candidates with an interactive
        recruiter copilot.
      </p>

      <div class="ats-metric-strip">
        <div class="ats-mini-stat">
          <strong>0–100 ATS Score</strong>
          <span>Weighted skills &amp; fit</span>
        </div>
        <div class="ats-mini-stat">
          <strong>Batch PDF Engine</strong>
          <span>Instant ranked shortlist</span>
        </div>
        <div class="ats-mini-stat">
          <strong>Candidate Copilot</strong>
          <span>Resume-grounded Q&amp;A</span>
        </div>
      </div>
    </div>

    <div class="ats-scanner-card" aria-hidden="true">
      <div class="ats-scan-beam"></div>

      <div class="ats-scanner-top">
        <div class="ats-doc-identity">
          <div class="ats-avatar">AR</div>
          <div>
            <div class="ats-doc-name">Candidate Shortlist #1</div>
            <div class="ats-doc-role">Senior Backend &amp; AI Engineer</div>
          </div>
        </div>

        <div class="ats-ring-wrap">
          <svg viewBox="0 0 92 92" width="74" height="74">
            <defs>
              <linearGradient id="atsScoreGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#0284c7" />
                <stop offset="100%" stop-color="#10b981" />
              </linearGradient>
            </defs>
            <circle cx="46" cy="46" r="40" fill="none" stroke="{t["ring_track"]}" stroke-width="7" />
            <circle
              class="ats-ring-progress"
              cx="46" cy="46" r="40"
              fill="none"
              stroke="url(#atsScoreGrad)"
              stroke-width="7"
              stroke-linecap="round"
              stroke-dasharray="251.2"
              stroke-dashoffset="20.1"
              transform="rotate(-90 46 46)"
            />
          </svg>
          <div class="ats-ring-label">
            <strong>92</strong>
            <span>SCORE</span>
          </div>
        </div>
      </div>

      <div class="ats-doc-bars">
        <div class="ats-bar" style="width: 88%;"></div>
        <div class="ats-bar" style="width: 72%;"></div>
        <div class="ats-bar" style="width: 60%;"></div>
      </div>

      <div class="ats-chips-label">Matched requirements</div>
      <div class="ats-chips">
        <span class="ats-chip">Python ✓</span>
        <span class="ats-chip">FastAPI ✓</span>
        <span class="ats-chip">LangChain ✓</span>
        <span class="ats-chip">PostgreSQL ✓</span>
        <span class="ats-chip">Docker ✓</span>
      </div>

      <div class="ats-scanner-footer">
        <span>● Strong Match · Shortlist Ready</span>
        <span style="color:{t["doc_role"]};">5+ yrs exp</span>
      </div>
    </div>
  </div>
</section>
"""


def build_pipeline_html(t: dict) -> str:
    return f"""
<style>
  @keyframes pipeFade {{
    from {{ opacity: 0; transform: translate3d(0, 14px, 0); }}
    to {{ opacity: 1; transform: translate3d(0, 0, 0); }}
  }}
  @keyframes pipePulse {{
    0% {{ transform: translateX(-100%); }}
    100% {{ transform: translateX(320%); }}
  }}
  .ats-pipe-wrap {{
    margin-top: 0.75rem;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  }}
  .ats-pipe-header {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 0.9rem;
    flex-wrap: wrap;
    gap: 0.5rem;
  }}
  .ats-pipe-heading {{
    color: {t["pipe_heading"]};
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: -0.01em;
  }}
  .ats-pipe-sub {{
    color: {t["pipe_sub"]};
    font-size: 0.85rem;
  }}
  .ats-pipe-track {{
    position: relative;
    height: 3px;
    border-radius: 999px;
    background: {t["pipe_track"]};
    overflow: hidden;
    margin-bottom: 1rem;
  }}
  .ats-pipe-beam {{
    width: 32%;
    height: 100%;
    background: linear-gradient(90deg, transparent, #0ea5e9, #10b981, transparent);
    animation: pipePulse 3.2s linear infinite;
  }}
  .ats-pipe-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
  }}
  .ats-step-card {{
    background: {t["step_bg"]};
    border: 1px solid {t["step_border"]};
    border-radius: 14px;
    padding: 1.15rem 1.2rem;
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
    animation: pipeFade 0.6s cubic-bezier(0.22, 1, 0.36, 1) both;
  }}
  .ats-step-card:nth-child(2) {{ animation-delay: 0.08s; }}
  .ats-step-card:nth-child(3) {{ animation-delay: 0.16s; }}
  .ats-step-card:nth-child(4) {{ animation-delay: 0.24s; }}
  .ats-step-card:hover {{
    transform: translateY(-4px);
    border-color: rgba(14, 165, 233, 0.55);
    box-shadow: {t["step_shadow"]};
  }}
  .ats-step-num {{
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    color: {t["step_num_text"]};
    background: {t["step_num_bg"]};
    border: 1px solid rgba(14, 165, 233, 0.28);
    padding: 0.18rem 0.5rem;
    border-radius: 6px;
    margin-bottom: 0.65rem;
  }}
  .ats-step-title {{
    color: {t["step_title"]};
    font-weight: 700;
    font-size: 0.96rem;
    margin-bottom: 0.35rem;
  }}
  .ats-step-desc {{
    color: {t["step_desc"]};
    font-size: 0.84rem;
    line-height: 1.5;
    margin: 0;
  }}
  @media (max-width: 900px) {{
    .ats-pipe-grid {{
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
  }}
  @media (max-width: 560px) {{
    .ats-pipe-grid {{
      grid-template-columns: 1fr;
    }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    .ats-pipe-beam, .ats-step-card {{ animation: none !important; }}
  }}
</style>

<section class="ats-pipe-wrap" aria-label="Screening Workflow Pipeline">
  <div class="ats-pipe-header">
    <span class="ats-pipe-heading">Automated hiring workflow</span>
    <span class="ats-pipe-sub">Four steps from raw PDFs to interview-ready insights</span>
  </div>
  <div class="ats-pipe-track"><div class="ats-pipe-beam"></div></div>
  <div class="ats-pipe-grid">
    <div class="ats-step-card">
      <span class="ats-step-num">STEP 01</span>
      <div class="ats-step-title">Upload PDF resumes</div>
      <p class="ats-step-desc">Drop single or multi-resume batches alongside your target job description.</p>
    </div>
    <div class="ats-step-card">
      <span class="ats-step-num">STEP 02</span>
      <div class="ats-step-title">AI skill extraction</div>
      <p class="ats-step-desc">Parse experience, education, matched requirements, and missing gaps automatically.</p>
    </div>
    <div class="ats-step-card">
      <span class="ats-step-num">STEP 03</span>
      <div class="ats-step-title">Ranked shortlist</div>
      <p class="ats-step-desc">Review candidates sorted 0–100 with visual analytics and one-click CSV export.</p>
    </div>
    <div class="ats-step-card">
      <span class="ats-step-num">STEP 04</span>
      <div class="ats-step-title">Candidate copilot</div>
      <p class="ats-step-desc">Ask targeted interview and background questions grounded strictly in each resume.</p>
    </div>
  </div>
</section>
"""


tokens = get_theme_tokens(get_active_theme())

st.html(build_hero_html(tokens))

st.space("small")

cta_col1, cta_col2, cta_col3 = st.columns([1.4, 1, 1], gap="medium")
with cta_col1:
    if st.button(
        "Start screening resumes",
        key="home_cta_screen",
        icon=":material/rocket_launch:",
        type="primary",
        width="stretch",
    ):
        st.switch_page("app_pages/screener.py")

with cta_col2:
    if st.button(
        "Explore analytics",
        key="home_cta_analytics",
        icon=":material/analytics:",
        width="stretch",
    ):
        st.switch_page("app_pages/analytics.py")

with cta_col3:
    if st.button(
        "Open candidate chat",
        key="home_cta_chat",
        icon=":material/forum:",
        width="stretch",
    ):
        st.switch_page("app_pages/chat.py")

st.space("small")
st.html(build_pipeline_html(tokens))

results = st.session_state.get("results", [])
if results:
    st.space("medium")
    st.subheader("Current session snapshot", icon=":material/monitoring:")
    total = len(results)
    avg_score = sum(r.get("ats_score", 0) for r in results) / total
    strong = sum(1 for r in results if r.get("ats_score", 0) >= 80)
    top_name = results[0].get("candidate_name", "Unknown")

    with st.grid(4, gap="medium"):
        st.metric("Resumes screened", total, border=True, height="stretch")
        st.metric("Average ATS score", f"{avg_score:.1f}/100", border=True, height="stretch")
        st.metric("Strong matches (80+)", strong, border=True, height="stretch")
        st.metric("Top ranked candidate", top_name, border=True, height="stretch")

render_footer()
