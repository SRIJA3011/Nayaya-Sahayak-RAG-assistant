"""
Nyaya Sahayak — Indian Legal Research Assistant
app.py: Streamlit entry point
"""
from __future__ import annotations

import logging
import os
import tempfile

import streamlit as st
from dotenv import load_dotenv

load_dotenv(override=True)

from src.config import EMBEDDING_MODEL, GROQ_API_KEY, GROQ_MODEL
from src.data_loader import DataLoader
from src.document_processor import DocumentProcessor
from src.query_engine import QueryEngine
from src.summarizer import CaseStudySummarizer
from src.ui import (
    inject_global_css,
    render_empty_state,
    render_footer,
    render_hero,
    render_history_tab,
    render_search_form,
    render_search_result,
    render_sidebar,
    render_stat_cards,
    render_suggestion_chips,
    render_summarizer_tab,
    render_summary_result,
)
from src.vector_store import VectorStoreManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Nyaya Sahayak — Indian Legal Research",
    page_icon="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90' fill='%234a90d9'>N</text></svg>",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()

# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------
_STATE_DEFAULTS: dict = {
    "vector_store": None,
    "query_engine": None,
    "data_loaded": False,
    "stats": {},
    "last_answer": None,
    "history": [],
    "pending_query": "",
    "chip_trigger_search": False,
}
for _k, _v in _STATE_DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v


# ---------------------------------------------------------------------------
# Session helpers — never write to widget keys directly
# ---------------------------------------------------------------------------
def _clear_query() -> None:
    st.session_state.pending_query = ""
    st.session_state.last_answer = None
    st.session_state.chip_trigger_search = False


def _set_query_and_search(q: str) -> None:
    st.session_state.pending_query = q
    st.session_state.chip_trigger_search = True
    st.rerun()


def _execute_search(question: str) -> None:
    """Run the query engine and persist results in session state."""
    st.session_state.pending_query = question

    with st.spinner("Searching legal provisions..."):
        try:
            result = st.session_state.query_engine.answer(question)
        except Exception as exc:
            logger.error("Query engine error: %s", exc, exc_info=True)
            result = {
                "answer": "The search could not be completed. Please try again.",
                "sources": [],
                "results": [],
                "query_type": "general_legal_search",
                "confidence": 0.0,
            }

    st.session_state.last_answer = result
    st.session_state.history.insert(0, {"question": question, "result": result})
    st.session_state.history = st.session_state.history[:10]


# ---------------------------------------------------------------------------
# Knowledge base — cached so embeddings are built only once per session
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def _build_knowledge_base() -> tuple:
    loader = DataLoader()
    chunks, metadata = loader.load_all()
    store = VectorStoreManager(EMBEDDING_MODEL)
    store.create_index(chunks, metadata)
    stats = {
        "total": len(chunks),
        "constitution": sum(m["type"] == "constitution" for m in metadata),
        "bns": sum(m["type"] == "bns" for m in metadata),
    }
    return store, stats


# ---------------------------------------------------------------------------
# Boot — runs only when data_loaded is False
# ---------------------------------------------------------------------------
if not st.session_state.data_loaded:
    # Check if API key is available before starting
    if not GROQ_API_KEY:
        st.error(
            "GROQ_API_KEY is missing. Please add it to Streamlit secrets (or .env for local development)."
        )
        st.stop()

    with st.spinner("Preparing the legal knowledge base — this takes a moment on first run..."):
        try:
            _store, _stats = _build_knowledge_base()
            st.session_state.vector_store = _store
            st.session_state.stats = _stats
            st.session_state.query_engine = QueryEngine(GROQ_API_KEY, _store, GROQ_MODEL)
            st.session_state.data_loaded = True
        except FileNotFoundError as exc:
            st.error(f"Data file missing: {exc}")
            st.stop()
        except ValueError as exc:
            st.error(f"Knowledge base error: {exc}")
            st.stop()
        except Exception as exc:
            logger.error("Startup failed: %s", exc, exc_info=True)
            st.error(
                "The application could not start. Please check the data folder and try again."
            )
            st.stop()

stats = st.session_state.stats

# ---------------------------------------------------------------------------
# Sidebar callbacks
# ---------------------------------------------------------------------------
def _on_new_search() -> None:
    _clear_query()
    st.rerun()


def _on_clear_history() -> None:
    st.session_state.history = []
    st.rerun()


def _on_history_select(item: dict) -> None:
    st.session_state.last_answer = item["result"]
    st.session_state.pending_query = item["question"]
    st.session_state.chip_trigger_search = False
    st.rerun()


render_sidebar(
    history=st.session_state.history,
    on_new_search=_on_new_search,
    on_clear_history=_on_clear_history,
    on_history_select=_on_history_select,
)

# ---------------------------------------------------------------------------
# Main layout
# ---------------------------------------------------------------------------
render_hero(stats.get("total", 0))
render_stat_cards(stats, len(st.session_state.history))

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

tab_research, tab_summarize, tab_history = st.tabs(
    ["Legal Research", "Case Summarizer", "Search History"]
)

# ============================================================
# TAB 1 — Legal Research
# ============================================================
with tab_research:
    st.markdown('<div class="ns-section">Ask a Legal Question</div>', unsafe_allow_html=True)

    search_submitted, clear_submitted, question_input = render_search_form(
        st.session_state.pending_query
    )

    render_suggestion_chips(on_chip_click=_set_query_and_search)

    if clear_submitted:
        _clear_query()
        st.rerun()

    search_requested = search_submitted or st.session_state.chip_trigger_search

    if search_requested:
        if search_submitted:
            active_question = question_input
        else:
            active_question = st.session_state.pending_query.strip()

        st.session_state.chip_trigger_search = False

        if not active_question:
            st.warning("Please enter a legal question before searching.")
        else:
            _execute_search(active_question)

    if not st.session_state.last_answer and not search_requested:
        render_empty_state()

    if st.session_state.last_answer:
        render_search_result(st.session_state.last_answer)

# ============================================================
# TAB 2 — Case Summarizer
# ============================================================
with tab_summarize:
    render_summarizer_tab()

    uploaded = st.file_uploader(
        "Upload PDF document",
        type=["pdf"],
        help="Upload a text-based PDF. Scanned image PDFs may not extract correctly.",
        key="pdf_upload",
    )

    if uploaded:
        st.success(f"Selected: {uploaded.name} ({len(uploaded.getvalue()) // 1024} KB)")

        if st.button("Generate structured summary", type="primary", key="btn_summarize"):
            tmp_path = None
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(uploaded.getvalue())
                    tmp_path = tmp.name

                processor = DocumentProcessor()
                with st.spinner("Extracting text from document..."):
                    raw_text = processor.extract_text_from_pdf(tmp_path)

                if not raw_text.strip():
                    st.error(
                        "No readable text could be extracted. "
                        "This may be a scanned or image-based PDF."
                    )
                else:
                    with st.spinner("Analyzing and summarizing the document..."):
                        summarizer = CaseStudySummarizer(GROQ_API_KEY, GROQ_MODEL)
                        summary_result = summarizer.summarize(raw_text)

                    render_summary_result(summary_result["summary"])

                    chunks_note = (
                        f"Processed {summary_result.get('chunks_processed', 1)} segment(s), "
                        f"{summary_result.get('original_length', 0):,} characters extracted."
                    )
                    st.caption(chunks_note)

                    st.download_button(
                        "Download summary as text",
                        summary_result["summary"],
                        file_name="nyaya_sahayak_summary.txt",
                        mime="text/plain",
                        key="btn_download_summary",
                    )

            except Exception as exc:
                logger.error("PDF summarization error: %s", exc, exc_info=True)
                st.error(
                    "The document could not be processed. Please try again or upload a different file."
                )
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    os.unlink(tmp_path)

# ============================================================
# TAB 3 — Search History
# ============================================================
with tab_history:
    render_history_tab(
        history=st.session_state.history,
        on_clear_all=_on_clear_history,
    )

render_footer()
