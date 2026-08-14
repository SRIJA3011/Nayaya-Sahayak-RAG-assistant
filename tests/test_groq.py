"""
Smoke test for the Groq API connection.
Requires a valid GROQ_API_KEY in .env.
Run with: python -m pytest tests/test_groq.py -v -s
"""
import os
import pytest
from dotenv import load_dotenv

load_dotenv(override=True)


def test_groq_api_key_present():
    key = os.getenv("GROQ_API_KEY", "").strip()
    assert key, "GROQ_API_KEY is missing from .env"


def test_groq_client_generates_response():
    """Integration test — requires a live GROQ_API_KEY."""
    key = os.getenv("GROQ_API_KEY", "").strip()
    model = os.getenv("GROQ_MODEL", os.getenv("LLM_MODEL", "openai/gpt-oss-120b")).strip()

    if not key:
        pytest.skip("GROQ_API_KEY not set — skipping live API test")

    from src.groq_client import GroqLegalClient

    client = GroqLegalClient(key, model)
    response = client.generate(
        system_prompt="You are a helpful assistant. Answer briefly.",
        user_prompt="Reply with exactly: OK",
    )
    assert isinstance(response, str)
    assert len(response) > 0
