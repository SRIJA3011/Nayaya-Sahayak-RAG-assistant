import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv(override=True)

# ---------------------------------------------------------------------------
# API configuration — read from secrets (Streamlit Cloud) or .env (local)
# ---------------------------------------------------------------------------

def _get_secret_or_env(key: str, default: str = "") -> str:
    """Try st.secrets first, then os.getenv, then default."""
    try:
        value = st.secrets.get(key)
        if value:
            return str(value).strip()
    except Exception:
        pass
    return os.getenv(key, default).strip()

GROQ_API_KEY: str = _get_secret_or_env("GROQ_API_KEY")
GROQ_MODEL: str = _get_secret_or_env("GROQ_MODEL", "openai/gpt-oss-120b")
EMBEDDING_MODEL: str = _get_secret_or_env(
    "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)

# ---------------------------------------------------------------------------
# Application branding
# ---------------------------------------------------------------------------
APP_TITLE: str = "Nyaya Sahayak"
APP_SUBTITLE: str = (
    "Search and understand the Constitution of India "
    "and Bharatiya Nyaya Sanhita, 2023"
)

# ---------------------------------------------------------------------------
# UI theme tokens
# ---------------------------------------------------------------------------
THEME_BG: str = "#0d1b2a"
THEME_BG_ALT: str = "#1a2332"
THEME_CARD: str = "rgba(255, 255, 255, 0.05)"
THEME_ACCENT: str = "#4a90d9"
THEME_TEXT: str = "#e8edf5"
THEME_TEXT_SECONDARY: str = "#94a3b8"
THEME_BORDER: str = "rgba(255, 255, 255, 0.08)"

# ---------------------------------------------------------------------------
# About section content
# ---------------------------------------------------------------------------
ABOUT_INTRO: str = (
    "Nyaya Sahayak is an AI-assisted legal research tool for Indian law, "
    "designed to help students, researchers, and citizens explore foundational "
    "legal texts through natural-language search."
)

ABOUT_DISCLAIMER: str = """
**Disclaimer:** This tool provides AI-generated information based on legal documents.
It does not constitute legal advice. Always verify with authoritative legal sources
for critical matters.
"""

# ---------------------------------------------------------------------------
# UI content
# ---------------------------------------------------------------------------
SEARCH_PLACEHOLDER: str = 'Ask a legal question... (e.g., "What is Article 21?")'

SUGGESTED_QUERIES: list[str] = [
    "What is Article 21?",
    "Which article provides freedom of speech?",
    "Which article deals with right to education?",
    "Which article provides equality?",
    "Which BNS section deals with theft?",
    "Which BNS section deals with murder?",
    "Which BNS section deals with rape?",
]

# Supplementary dark-theme CSS
DARK_THEME_CSS: str = """
    .stApp {
        background: #0d1b2a;
        color: #e8edf5;
    }
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.5rem;
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: rgba(255, 255, 255, 0.15);
        transform: translateY(-2px);
    }
    .stTextInput input {
        background: #1a2332 !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 12px !important;
        color: #e8edf5 !important;
        padding: 0.75rem 1.25rem !important;
        font-size: 1rem !important;
    }
    .stButton button {
        border-radius: 20px !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
    }
    .stButton button:hover {
        transform: scale(1.02) !important;
    }
    .suggestion-chip {
        background: #1a2332;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        padding: 0.5rem 1.25rem;
        color: #e8edf5;
        cursor: pointer;
        transition: all 0.2s ease;
        font-size: 0.9rem;
        display: inline-block;
        margin: 0.25rem;
    }
    .suggestion-chip:hover {
        background: #4a90d9;
        border-color: #4a90d9;
        transform: scale(1.02);
    }
    .search-result {
        animation: fadeInUp 0.4s ease forwards;
    }
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .sidebar-text {
        color: #94a3b8 !important;
    }
    .sidebar-heading {
        color: #e8edf5 !important;
        font-weight: 600;
        margin-top: 1rem;
    }
"""

# ---------------------------------------------------------------------------
# Session state keys (reference constants for UI modules)
# ---------------------------------------------------------------------------
SESSION_KEYS: dict[str, str] = {
    "query": "question_input",
    "results": "search_results",
    "history": "search_history",
    "loading": "is_loading",
}