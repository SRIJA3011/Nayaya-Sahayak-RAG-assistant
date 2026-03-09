import re
from typing import List, Dict, Any
from langchain_groq import ChatGroq
import streamlit as st

class QueryEngine:  # Note: Class name is QueryEngine
    """Handles legal queries using RAG"""
    
    def __init__(self, groq_api_key: str, vector_store, model_name: str = "llama-3.3-70b-versatile"):
        self.vector_store = vector_store
        self.llm = ChatGroq(
            temperature=0.1,
            groq_api_key=groq_api_key,
            model_name=model_name,
            streaming=True
        )
    
    def answer(self, question: str) -> Dict[str, Any]:
        """Answer a legal question"""
        
        # Find relevant sections
        results = self.vector_store.search(question, k=3)
        
        if not results:
            return {
                'answer': "I couldn't find information about this in my legal database. Please try rephrasing your question.",
                'sources': []
            }
        
        # Prepare context
        contexts = []
        sources = []
        
        for chunk, score, meta in results:
            contexts.append(chunk)
            doc_name = meta['metadata'].get('document', 'Legal Document')
            section = meta.get('section_num', '')
            
            if section:
                sources.append(f"{doc_name} - Section {section}")
            else:
                sources.append(doc_name)
        
        context_text = "\n\n---\n\n".join(contexts)
        
        # Create prompt
        prompt = f"""You are a Legal Assistant. Answer the question based ONLY on the provided legal text below.

LEGAL TEXT:
{context_text}

QUESTION: {question}

INSTRUCTIONS:
- Give a clear, concise answer in 3-4 points
- Use simple language
- Mention the specific section/article numbers
- If the exact answer isn't in the text, say so

ANSWER:"""
        
        # Get response
        with st.spinner("Finding answer..."):
            response = self.llm.invoke(prompt)
        
        return {
            'answer': response.content,
            'sources': list(set(sources))  # Remove duplicates
        }