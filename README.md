# Nyaya Sahayak

AI-assisted legal research application for the Indian Constitution and Bharatiya Nyaya Sanhita (BNS).

## Features

- Natural-language legal queries such as "Which BNS section deals with theft?"
- Exact Article / Section lookup
- Hybrid semantic + lexical retrieval using Sentence Transformers + FAISS
- Grounded answer generation with Groq
- Source/retrieval relevance display
- PDF case/judgment summarization
- Search history
- Streamlit responsive dashboard-style UI

## Python

Designed for Python 3.14.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your new Groq key.

```env
GROQ_API_KEY=your_new_key
GROQ_MODEL=openai/gpt-oss-120b
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

Run:

```powershell
streamlit run app.py
```

## Security

Never commit `.env` or an API key to GitHub. If a key is exposed, revoke it and create a new one.
