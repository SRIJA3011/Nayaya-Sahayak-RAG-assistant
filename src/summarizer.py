from typing import Dict, Any
from langchain_groq import ChatGroq
import streamlit as st

class CaseStudySummarizer:
    """Handles summarization of uploaded case studies"""
    
    def __init__(self, groq_api_key: str):
        self.llm = ChatGroq(
            temperature=0.5,
            groq_api_key=groq_api_key,
            model_name="llama-3.3-70b-versatile",  # Updated model
            streaming=False
        )
    
    def create_summary_prompt(self, text: str) -> str:
        """Create prompt for case study summarization"""
        
        prompt = f"""You are a Legal Document Summarizer. Please analyze the following case study and provide a structured summary.

CASE STUDY TEXT:
{text}

Please provide a comprehensive summary with the following sections:

1. CASE OVERVIEW (2-3 sentences)
2. KEY FACTS (bullet points)
3. LEGAL ISSUES INVOLVED (bullet points)
4. JUDGMENT/OUTCOME (detailed)
5. IMPORTANT LEGAL PRINCIPLES ESTABLISHED
6. SECTIONS/ACTS REFERENCED
7. SIGNIFICANCE OF THIS CASE

SUMMARY:"""

        return prompt
    
    def summarize(self, text: str) -> Dict[str, Any]:
        """Summarize a case study"""
        
        # Handle long texts
        if len(text) > 15000:
            text = text[:15000] + "... [truncated for length]"
            st.warning("Case study is very long. Showing summary of first portion.")
        
        prompt = self.create_summary_prompt(text)
        
        try:
            # Get summary from Groq
            response = self.llm.invoke(prompt)
            
            return {
                'summary': response.content,
                'original_length': len(text)
            }
        except Exception as e:
            st.error(f"Summarization failed: {str(e)}")
            return {
                'summary': f"Error generating summary: {str(e)}",
                'original_length': len(text)
            }