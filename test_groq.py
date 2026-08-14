import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv(override=True)

api_key = os.getenv("GROQ_API_KEY")

print("Key loaded:", bool(api_key))
print("Key prefix:", api_key[:8] if api_key else "NONE")

client = Groq(api_key=api_key)

response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role": "user",
            "content": "Say hello in one sentence."
        }
    ],
    temperature=0.1,
)

print(response.choices[0].message.content)