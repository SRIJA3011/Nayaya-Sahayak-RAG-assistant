import logging
from typing import Any, Dict, List

from src.groq_client import GroqLegalClient

logger = logging.getLogger(__name__)

# Approximate character limit per chunk sent to the LLM for summarization.
_CHUNK_SIZE = 6000
# Maximum number of page chunks to summarize individually (cost/latency guard).
_MAX_CHUNKS = 5

_CHUNK_SYSTEM = """You are a legal-document summarization assistant.
Summarize only what is present in the supplied text segment. Never invent a judgment,
party, section, date, or legal principle. If something is not present, say so."""

_FINAL_SYSTEM = """You are a legal-document summarization assistant.
You will receive a series of partial summaries of different sections of the same document.
Combine them into one coherent, structured summary. Do not add any information that was not
present in the partial summaries."""

_FINAL_STRUCTURE = """Produce the combined summary with these sections (only include sections
that have content):

CASE OVERVIEW
KEY FACTS
LEGAL ISSUES
JUDGMENT / OUTCOME
LEGAL PRINCIPLES
SECTIONS / ARTICLES / ACTS REFERENCED
SIGNIFICANCE

Keep it clear and useful for a student or legal researcher."""


def _split_into_chunks(text: str, chunk_size: int = _CHUNK_SIZE) -> List[str]:
    """Split text into chunks of approximately chunk_size characters, respecting newlines."""
    chunks: List[str] = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + chunk_size, length)
        # Try to break at a paragraph boundary.
        if end < length:
            boundary = text.rfind("\n\n", start, end)
            if boundary > start:
                end = boundary
        chunks.append(text[start:end].strip())
        start = end
    return [c for c in chunks if c]


class CaseStudySummarizer:
    """Summarize legal case PDFs using a chunk-then-combine strategy."""

    def __init__(self, groq_api_key: str, model_name: str):
        self.llm = GroqLegalClient(groq_api_key, model_name)

    def _summarize_chunk(self, chunk_text: str, chunk_index: int, total_chunks: int) -> str:
        user = (
            f"Document segment {chunk_index} of {total_chunks}:\n\n"
            f"{chunk_text}\n\n"
            "Provide a concise factual summary of this segment. "
            "Note any sections, articles, parties, dates, or legal issues mentioned."
        )
        return self.llm.generate(_CHUNK_SYSTEM, user)

    def _combine_summaries(self, partial_summaries: List[str]) -> str:
        combined = "\n\n---\n\n".join(
            f"PARTIAL SUMMARY {i + 1}:\n{s}" for i, s in enumerate(partial_summaries)
        )
        user = f"{combined}\n\n{_FINAL_STRUCTURE}"
        return self.llm.generate(_FINAL_SYSTEM, user)

    def summarize(self, text: str) -> Dict[str, Any]:
        if not text.strip():
            return {
                "summary": "No readable text was extracted from the PDF.",
                "original_length": 0,
                "chunks_processed": 0,
            }

        original_length = len(text)
        chunks = _split_into_chunks(text, _CHUNK_SIZE)

        # Guard against very large documents — take evenly spaced chunks.
        if len(chunks) > _MAX_CHUNKS:
            step = len(chunks) // _MAX_CHUNKS
            chunks = [chunks[i * step] for i in range(_MAX_CHUNKS)]

        try:
            if len(chunks) == 1:
                # Single chunk — summarize directly with the full structure request.
                user = (
                    f"CASE DOCUMENT:\n{chunks[0]}\n\n"
                    f"{_FINAL_STRUCTURE}"
                )
                summary_text = self.llm.generate(_CHUNK_SYSTEM, user)
            else:
                partial = []
                for i, chunk in enumerate(chunks, start=1):
                    partial.append(self._summarize_chunk(chunk, i, len(chunks)))
                summary_text = self._combine_summaries(partial)

        except Exception as exc:
            logger.error("Case summarization failed: %s", exc, exc_info=True)
            summary_text = (
                "The document could not be summarized at this time. "
                "Please try again in a moment."
            )

        return {
            "summary": summary_text,
            "original_length": original_length,
            "chunks_processed": len(chunks),
        }
