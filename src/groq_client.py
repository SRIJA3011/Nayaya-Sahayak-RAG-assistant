from typing import List, Dict
from groq import Groq


class GroqLegalClient:
    """Small wrapper around the official Groq SDK."""

    def __init__(self, api_key: str, model: str):
        if not api_key:
            raise ValueError("GROQ_API_KEY is missing. Add it to .env and restart Streamlit.")
        self.client = Groq(api_key=api_key)
        self.model = model

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.1,
            max_completion_tokens=1800,
        )
        return response.choices[0].message.content or ""
