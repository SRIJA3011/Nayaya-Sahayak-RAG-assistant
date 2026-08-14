"""
Nyaya Sahayak — UI rendering helpers for the Streamlit frontend.
"""
from __future__ import annotations

import re
from typing import Any

import streamlit as st

from src.config import (
    APP_TITLE,
    APP_SUBTITLE,
    SEARCH_PLACEHOLDER,
    SUGGESTED_QUERIES,
    DARK_THEME_CSS,
    ABOUT_INTRO,
    ABOUT_DISCLAIMER,
    THEME_ACCENT,
    THEME_BG,
    THEME_TEXT,
    THEME_TEXT_SECONDARY,
    THEME_BG_ALT,
    THEME_CARD,
    THEME_BORDER,
    GROQ_API_KEY,
    GROQ_MODEL,
    SESSION_KEYS,
)


# ---------------------------------------------------------------------------
# Global CSS — dark theme with glass-morphism
# ---------------------------------------------------------------------------

def inject_global_css() -> None:
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

:root {{
    --ns-bg:          {THEME_BG};
    --ns-bg-alt:      {THEME_BG_ALT};
    --ns-card:        {THEME_CARD};
    --ns-accent:      {THEME_ACCENT};
    --ns-text:        {THEME_TEXT};
    --ns-text-muted:  {THEME_TEXT_SECONDARY};
    --ns-border:      {THEME_BORDER};
    --ns-radius:      14px;
    --ns-blur:        12px;
}}

/* ── Base ── */
* {{ box-sizing: border-box; }}
html, body, .stApp {{
    font-family: 'Inter', system-ui, sans-serif !important;
    background: var(--ns-bg) !important;
    color: var(--ns-text) !important;
}}
.block-container {{
    max-width: 1160px !important;
    padding: 1.5rem 2rem 4rem !important;
}}
header[data-testid="stHeader"] {{
    background: transparent !important;
}}
.stMarkdown, .stMarkdown p, .stMarkdown li {{
    color: var(--ns-text) !important;
}}
.stCaption {{ color: var(--ns-text-muted) !important; }}

/* ── Sidebar ── */
[data-testid="stSidebar"] {{
    background: var(--ns-bg-alt) !important;
    border-right: 1px solid var(--ns-border) !important;
}}
[data-testid="stSidebar"] .stMarkdown h2 {{
    font-size: 1.1rem !important;
    font-weight: 700 !important;
    color: var(--ns-text) !important;
    letter-spacing: -.02em;
}}
[data-testid="stSidebar"] .stMarkdown h3 {{
    font-size: .82rem !important;
    font-weight: 600 !important;
    color: var(--ns-text-muted) !important;
    text-transform: uppercase;
    letter-spacing: .07em;
    margin-top: 1.4rem !important;
}}
[data-testid="stSidebar"] .stMarkdown p {{
    color: var(--ns-text-muted) !important;
    font-size: .88rem !important;
    line-height: 1.55 !important;
}}

/* ── Hero ── */
.ns-hero {{
    background: linear-gradient(135deg, #0a1628 0%, #1a2332 50%, #1e3a5f 100%);
    border: 1px solid var(--ns-border);
    border-radius: 20px;
    padding: 36px 40px;
    color: var(--ns-text);
    box-shadow: 0 20px 48px rgba(0, 0, 0, .35);
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
    backdrop-filter: blur(var(--ns-blur));
}}
.ns-hero::before {{
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 240px; height: 240px;
    border-radius: 50%;
    background: rgba(74, 144, 217, .06);
}}
.ns-hero h1 {{
    font-size: 2.4rem !important;
    font-weight: 700 !important;
    color: var(--ns-text) !important;
    letter-spacing: -.04em;
    margin: 0 0 6px 0 !important;
}}
.ns-hero .subtitle {{
    color: var(--ns-text-muted) !important;
    font-size: 1rem;
    margin: 0;
    font-weight: 400;
}}
.ns-pill {{
    display: inline-block;
    margin-top: 16px;
    margin-right: 8px;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(255, 255, 255, .06);
    border: 1px solid var(--ns-border);
    color: var(--ns-text-muted) !important;
    font-size: .78rem;
    font-weight: 500;
    transition: background .2s ease, border-color .2s ease;
}}
.ns-pill:hover {{
    background: rgba(74, 144, 217, .12);
    border-color: rgba(74, 144, 217, .3);
}}

/* ── Stat cards ── */
.ns-stat {{
    background: var(--ns-card);
    border: 1px solid var(--ns-border);
    border-radius: var(--ns-radius);
    padding: 18px 20px;
    backdrop-filter: blur(var(--ns-blur));
    transition: transform .2s ease, border-color .2s ease;
}}
.ns-stat:hover {{
    transform: translateY(-2px);
    border-color: rgba(74, 144, 217, .25);
}}
.ns-stat-value {{
    font-size: 1.75rem;
    font-weight: 700;
    color: var(--ns-text) !important;
    line-height: 1;
}}
.ns-stat-label {{
    font-size: .8rem;
    color: var(--ns-text-muted) !important;
    margin-top: 4px;
    font-weight: 500;
}}

/* ── Forms & inputs ── */
[data-testid="stForm"] {{
    background: var(--ns-card);
    border: 1px solid var(--ns-border);
    border-radius: var(--ns-radius);
    padding: 20px 22px 16px;
    backdrop-filter: blur(var(--ns-blur));
}}
div[data-testid="stTextInput"] input {{
    border: 1.5px solid var(--ns-border) !important;
    border-radius: 12px !important;
    min-height: 52px !important;
    font-size: 1rem !important;
    color: var(--ns-text) !important;
    background: rgba(255, 255, 255, .04) !important;
    font-family: 'Inter', sans-serif !important;
    padding: 12px 16px !important;
    transition: border-color .2s ease, box-shadow .2s ease;
}}
div[data-testid="stTextInput"] input:focus {{
    border-color: var(--ns-accent) !important;
    box-shadow: 0 0 0 3px rgba(74, 144, 217, .15) !important;
    outline: none !important;
}}
div[data-testid="stTextInput"] input::placeholder {{
    color: var(--ns-text-muted) !important;
    opacity: .7;
}}

/* ── Buttons ── */
.stButton > button,
.stFormSubmitButton > button {{
    border-radius: 10px !important;
    border: 1.5px solid var(--ns-border) !important;
    background: rgba(255, 255, 255, .04) !important;
    color: var(--ns-text) !important;
    font-weight: 500 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: .88rem !important;
    min-height: 42px;
    transition: all .2s ease;
}}
.stButton > button:hover,
.stFormSubmitButton > button:hover {{
    border-color: var(--ns-accent) !important;
    color: var(--ns-accent) !important;
    background: rgba(74, 144, 217, .1) !important;
    transform: translateY(-1px);
}}
.ns-primary .stButton > button,
.ns-primary .stFormSubmitButton > button {{
    background: var(--ns-accent) !important;
    color: #fff !important;
    border-color: var(--ns-accent) !important;
    font-weight: 600 !important;
}}
.ns-primary .stButton > button:hover,
.ns-primary .stFormSubmitButton > button:hover {{
    background: #3a7bc8 !important;
    border-color: #3a7bc8 !important;
    color: #fff !important;
}}
.ns-secondary .stFormSubmitButton > button {{
    background: transparent !important;
    color: var(--ns-text-muted) !important;
}}
.ns-secondary .stFormSubmitButton > button:hover {{
    color: var(--ns-text) !important;
    background: rgba(255, 255, 255, .06) !important;
}}

/* ── Suggestion chips ── */
.ns-chip-scroll {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin: 14px 0 6px;
    padding-bottom: 4px;
}}
.ns-chip-scroll .stButton > button {{
    border-radius: 999px !important;
    padding: 6px 16px !important;
    font-size: .82rem !important;
    min-height: 36px !important;
    background: var(--ns-card) !important;
    border-color: var(--ns-border) !important;
    color: var(--ns-text-muted) !important;
    backdrop-filter: blur(var(--ns-blur));
    white-space: nowrap;
    transition: transform .2s ease, background .2s ease, border-color .2s ease, color .2s ease;
}}
.ns-chip-scroll .stButton > button:hover {{
    transform: scale(1.03);
    background: rgba(74, 144, 217, .12) !important;
    border-color: rgba(74, 144, 217, .35) !important;
    color: var(--ns-text) !important;
}}

/* ── Section labels ── */
.ns-section {{
    font-size: .7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .1em;
    color: var(--ns-text-muted) !important;
    margin: 24px 0 10px;
}}

/* ── Result card — glass + fade-in ── */
@keyframes nsFadeIn {{
    from {{ opacity: 0; transform: translateY(8px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
}}
.ns-result-card {{
    background: var(--ns-card);
    border: 1px solid var(--ns-border);
    border-left: 4px solid var(--ns-accent);
    border-radius: var(--ns-radius);
    padding: 28px 30px;
    backdrop-filter: blur(var(--ns-blur));
    margin-top: 24px;
    animation: nsFadeIn .3s ease forwards;
}}
.ns-result-section {{
    margin-bottom: 20px;
}}
.ns-result-section:last-child {{
    margin-bottom: 0;
}}
.ns-result-label {{
    font-size: .7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .1em;
    color: var(--ns-accent) !important;
    margin-bottom: 8px;
}}
.ns-result-body {{
    color: var(--ns-text) !important;
    font-size: .95rem;
    line-height: 1.65;
}}
.ns-result-body p {{
    color: var(--ns-text) !important;
}}

/* ── Source cards ── */
.ns-source {{
    background: rgba(255, 255, 255, .03);
    border: 1px solid var(--ns-border);
    border-radius: var(--ns-radius);
    padding: 14px 18px;
    margin: 8px 0;
    display: flex;
    align-items: flex-start;
    gap: 12px;
    transition: border-color .2s ease;
    animation: nsFadeIn .3s ease forwards;
}}
.ns-source:hover {{
    border-color: rgba(74, 144, 217, .25);
}}
.ns-source-dot {{
    width: 8px; height: 8px;
    border-radius: 50%;
    background: var(--ns-accent);
    margin-top: 5px;
    flex-shrink: 0;
}}
.ns-source-title {{
    font-weight: 600;
    color: var(--ns-text) !important;
    font-size: .9rem;
}}
.ns-source-sub {{
    color: var(--ns-text-muted) !important;
    font-size: .78rem;
    margin-top: 2px;
}}
.ns-rel-bar {{
    background: rgba(255, 255, 255, .08);
    border-radius: 999px;
    height: 5px;
    overflow: hidden;
    margin-top: 6px;
}}
.ns-rel-fill {{
    height: 100%;
    background: linear-gradient(90deg, #2d6cb5, var(--ns-accent));
    border-radius: 999px;
    transition: width .4s ease;
}}

/* ── Tabs ── */
div[data-baseweb="tab-list"] {{
    gap: 4px;
    border-bottom: 1px solid var(--ns-border);
    background: transparent;
}}
button[data-baseweb="tab"] {{
    color: var(--ns-text-muted) !important;
    font-weight: 500 !important;
    font-size: .9rem !important;
    font-family: 'Inter', sans-serif !important;
    border-radius: 8px 8px 0 0 !important;
    padding: 8px 18px !important;
    background: transparent !important;
    transition: color .2s ease;
}}
button[data-baseweb="tab"][aria-selected="true"] {{
    color: var(--ns-accent) !important;
    font-weight: 600 !important;
    border-bottom: 2px solid var(--ns-accent) !important;
}}

/* ── Empty / loading states ── */
.ns-empty {{
    background: var(--ns-card);
    border: 1px dashed var(--ns-border);
    border-radius: var(--ns-radius);
    padding: 48px 32px;
    text-align: center;
    color: var(--ns-text-muted) !important;
    margin-top: 20px;
    backdrop-filter: blur(var(--ns-blur));
}}
.ns-empty-title {{
    font-weight: 600;
    color: var(--ns-text) !important;
    font-size: 1rem;
    margin-bottom: 6px;
}}

/* ── Disclaimer ── */
.ns-disclaimer {{
    background: rgba(217, 119, 6, .08);
    border: 1px solid rgba(217, 119, 6, .25);
    border-radius: 10px;
    padding: 10px 14px;
    color: #fbbf24 !important;
    font-size: .8rem;
    margin-top: 24px;
}}

/* ── Footer ── */
.ns-footer {{
    text-align: center;
    color: var(--ns-text-muted) !important;
    font-size: .78rem;
    padding: 32px 0 12px;
    border-top: 1px solid var(--ns-border);
    margin-top: 40px;
}}

/* ── History ── */
.ns-history-meta {{
    color: var(--ns-text-muted) !important;
    font-size: .78rem;
}}

/* ── File uploader ── */
[data-testid="stFileUploader"] {{
    background: var(--ns-card);
    border: 1px dashed var(--ns-border);
    border-radius: var(--ns-radius);
    padding: 8px;
}}
[data-testid="stFileUploader"] label {{
    color: var(--ns-text-muted) !important;
}}

/* ── Expander ── */
[data-testid="stExpander"] {{
    background: var(--ns-card) !important;
    border: 1px solid var(--ns-border) !important;
    border-radius: var(--ns-radius) !important;
}}
[data-testid="stExpander"] summary {{
    color: var(--ns-text) !important;
}}

/* ── Alerts ── */
[data-testid="stAlert"] {{
    background: var(--ns-card) !important;
    border: 1px solid var(--ns-border) !important;
    color: var(--ns-text) !important;
}}

{DARK_THEME_CSS}
</style>
""",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Answer parsing — split structured LLM output into display sections
# ---------------------------------------------------------------------------

_ANSWER_SECTIONS = (
    ("direct_answer", r"DIRECT\s+ANSWER\s*:"),
    ("legal_basis", r"LEGAL\s+BASIS\s*:"),
    ("explanation", r"EXPLANATION\s*:"),
    ("limitation", r"LIMITATION\s*:"),
)


def parse_answer_sections(answer_text: str) -> dict[str, str]:
    """Parse structured answer text into named sections."""
    if not answer_text or not answer_text.strip():
        return {"direct_answer": "", "legal_basis": "", "explanation": "", "limitation": ""}

    text = answer_text.strip()
    positions: list[tuple[int, str, re.Match[str]]] = []

    for key, pattern in _ANSWER_SECTIONS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            positions.append((match.start(), key, match))

    if not positions:
        return {
            "direct_answer": text,
            "legal_basis": "",
            "explanation": "",
            "limitation": "",
        }

    positions.sort(key=lambda item: item[0])
    sections: dict[str, str] = {
        "direct_answer": "",
        "legal_basis": "",
        "explanation": "",
        "limitation": "",
    }

    for idx, (_start, key, match) in enumerate(positions):
        content_start = match.end()
        content_end = positions[idx + 1][2].start() if idx + 1 < len(positions) else len(text)
        sections[key] = text[content_start:content_end].strip()

    return sections


# ---------------------------------------------------------------------------
# Render helpers
# ---------------------------------------------------------------------------

def render_sidebar(
    history: list[dict[str, Any]],
    on_new_search,
    on_clear_history,
    on_history_select,
) -> None:
    with st.sidebar:
        st.markdown("## Nyaya Sahayak")
        st.caption("Indian Legal Research Assistant")

        st.markdown("---")

        if st.button("New Search", use_container_width=True, key="sb_new"):
            on_new_search()

        st.markdown("### Recent Searches")
        if not history:
            st.caption("No searches yet.")
        else:
            for idx, item in enumerate(history[:8]):
                label = item["question"][:48] + ("…" if len(item["question"]) > 48 else "")
                if st.button(label, key=f"hist_nav_{idx}", use_container_width=True):
                    on_history_select(item)

        st.markdown("### About")
        with st.expander("About Nyaya Sahayak", expanded=False):
            st.markdown(ABOUT_INTRO)
            st.markdown(ABOUT_DISCLAIMER)

        st.markdown("---")
        if st.button("Clear history", use_container_width=True, key="sb_clear_hist"):
            on_clear_history()


def render_hero(stats_total: int) -> None:
    st.markdown(
        f"""
<div class="ns-hero">
    <h1>{APP_TITLE}</h1>
    <p class="subtitle">{APP_SUBTITLE}</p>
    <span class="ns-pill">Natural-language legal search</span>
    <span class="ns-pill">{stats_total:,} provisions indexed</span>
    <span class="ns-pill">Constitution &amp; BNS coverage</span>
</div>
""",
        unsafe_allow_html=True,
    )


def render_stat_cards(stats: dict[str, int], history_count: int) -> None:
    c1, c2, c3, c4 = st.columns(4)
    for col, val, lbl in [
        (c1, stats.get("total", 0), "Indexed provisions"),
        (c2, stats.get("constitution", 0), "Constitution articles"),
        (c3, stats.get("bns", 0), "BNS sections"),
        (c4, history_count, "Recent searches"),
    ]:
        with col:
            st.markdown(
                f'<div class="ns-stat">'
                f'<div class="ns-stat-value">{val:,}</div>'
                f'<div class="ns-stat-label">{lbl}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )


def render_suggestion_chips(on_chip_click) -> None:
    st.markdown(
        '<div class="ns-section" style="margin-top:10px">Suggested queries</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="ns-chip-scroll">', unsafe_allow_html=True)

    cols_per_row = 4
    for row_start in range(0, len(SUGGESTED_QUERIES), cols_per_row):
        row_queries = SUGGESTED_QUERIES[row_start : row_start + cols_per_row]
        chip_cols = st.columns(len(row_queries))
        for col_idx, query in enumerate(row_queries):
            global_idx = row_start + col_idx
            with chip_cols[col_idx]:
                if st.button(query, key=f"chip_{global_idx}", use_container_width=True):
                    on_chip_click(query)

    st.markdown("</div>", unsafe_allow_html=True)


def render_search_form(pending_query: str) -> tuple[bool, bool, str]:
    """
    Render the search form with Enter-key support via form_submit_button.

    Returns:
        (search_submitted, clear_submitted, question_text)
    """
    with st.form("legal_search_form", clear_on_submit=False):
        question = st.text_input(
            "Legal question",
            value=pending_query,
            placeholder=SEARCH_PLACEHOLDER,
            label_visibility="collapsed",
        )

        btn_col1, btn_col2, _spacer = st.columns([1, 1, 3])
        with btn_col1:
            st.markdown('<div class="ns-primary">', unsafe_allow_html=True)
            search_submitted = st.form_submit_button(
                "Search", use_container_width=True, type="primary"
            )
            st.markdown("</div>", unsafe_allow_html=True)
        with btn_col2:
            st.markdown('<div class="ns-secondary">', unsafe_allow_html=True)
            clear_submitted = st.form_submit_button("Clear", use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

    return search_submitted, clear_submitted, question.strip()


def render_empty_state() -> None:
    st.markdown(
        """
<div class="ns-empty">
    <div class="ns-empty-title">Start your legal research</div>
    Type a question above or select a suggested query to begin.
    Results are grounded in retrieved legal text from the Constitution of India
    and Bharatiya Nyaya Sanhita, 2023.
</div>
""",
        unsafe_allow_html=True,
    )


def render_search_result(result: dict[str, Any]) -> None:
    sections = parse_answer_sections(result.get("answer", ""))

    st.markdown('<div class="ns-result-card">', unsafe_allow_html=True)

    if sections["direct_answer"]:
        st.markdown('<div class="ns-result-label">Answer</div>', unsafe_allow_html=True)
        st.markdown('<div class="ns-result-body">', unsafe_allow_html=True)
        st.markdown(sections["direct_answer"])
        st.markdown("</div>", unsafe_allow_html=True)

    if sections["legal_basis"]:
        st.markdown('<div class="ns-result-label">Legal Basis</div>', unsafe_allow_html=True)
        st.markdown('<div class="ns-result-body">', unsafe_allow_html=True)
        st.markdown(sections["legal_basis"])
        st.markdown("</div>", unsafe_allow_html=True)

    if sections["explanation"]:
        st.markdown('<div class="ns-result-label">Explanation</div>', unsafe_allow_html=True)
        st.markdown('<div class="ns-result-body">', unsafe_allow_html=True)
        st.markdown(sections["explanation"])
        st.markdown("</div>", unsafe_allow_html=True)

    if sections["limitation"]:
        st.markdown('<div class="ns-result-label">Limitation</div>', unsafe_allow_html=True)
        st.markdown('<div class="ns-result-body">', unsafe_allow_html=True)
        st.markdown(sections["limitation"])
        st.markdown("</div>", unsafe_allow_html=True)

    if not any(sections.values()):
        st.markdown('<div class="ns-result-label">Answer</div>', unsafe_allow_html=True)
        st.markdown(result.get("answer", ""))

    st.markdown("</div>", unsafe_allow_html=True)

    if result.get("results"):
        st.markdown('<div class="ns-section">Sources</div>', unsafe_allow_html=True)
        for src in result["results"]:
            relevance_pct = int(max(0.0, min(1.0, src.get("score", 0))) * 100)
            st.markdown(
                f"""
<div class="ns-source">
    <div class="ns-source-dot"></div>
    <div>
        <div class="ns-source-title">{src.get("label", "Legal provision")}</div>
        <div class="ns-source-sub">
            {src.get("document", "")} &mdash; {src.get("provision", "")}
        </div>
        <div class="ns-rel-bar">
            <div class="ns-rel-fill" style="width:{relevance_pct}%"></div>
        </div>
        <div style="font-size:.72rem;color:{THEME_TEXT_SECONDARY};margin-top:2px">
            Relevance: {relevance_pct}%
        </div>
    </div>
</div>
""",
                unsafe_allow_html=True,
            )

    st.markdown(
        '<div class="ns-disclaimer">'
        "Research aid only. Always verify critical legal matters against the original "
        "official text or consult a qualified legal professional."
        "</div>",
        unsafe_allow_html=True,
    )


def render_summarizer_tab() -> None:
    st.markdown(
        '<div class="ns-section">Summarize a Judgment or Case Document</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "Upload a text-based PDF judgment or case document. "
        "The system will extract structured information including key facts, legal issues, "
        "judgment, and referenced sections."
    )


def render_summary_result(summary_text: str) -> None:
    st.markdown(
        """
<div class="ns-result-card">
    <div class="ns-result-label">Document Summary</div>
""",
        unsafe_allow_html=True,
    )
    st.markdown(summary_text)
    st.markdown("</div>", unsafe_allow_html=True)


def render_history_tab(history: list[dict[str, Any]], on_clear_all) -> None:
    st.markdown('<div class="ns-section">Recent Searches</div>', unsafe_allow_html=True)

    if not history:
        st.markdown(
            '<div class="ns-empty">'
            '<div class="ns-empty-title">No search history</div>'
            "Your recent searches will appear here after you perform a search."
            "</div>",
            unsafe_allow_html=True,
        )
        return

    if st.button("Clear all history", key="btn_clear_hist_tab"):
        on_clear_all()

    for idx, item in enumerate(history):
        with st.expander(item["question"], expanded=(idx == 0)):
            result = item["result"]
            sections = parse_answer_sections(result.get("answer", ""))
            display_text = (
                sections["direct_answer"]
                or result.get("answer", "")
            )
            st.markdown(display_text)
            if result.get("sources"):
                st.markdown("**Sources:**")
                for source in result["sources"]:
                    st.markdown(f"- {source}")
            st.markdown(
                f'<div class="ns-history-meta">'
                f'{len(result.get("results", []))} provision(s) retrieved'
                f'</div>',
                unsafe_allow_html=True,
            )


def render_footer() -> None:
    st.markdown(
        '<div class="ns-footer">'
        "Nyaya Sahayak &mdash; Indian legal research assistant. "
        "Answers are grounded in retrieved legal text. "
        "Always verify with authoritative sources."
        "</div>",
        unsafe_allow_html=True,
    )