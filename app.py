import os
from dotenv import load_dotenv
import streamlit as st
import tempfile

# Page config
st.set_page_config(
    page_title="Nyaya Sahayak",
    page_icon="⚖️",
    layout="centered"
)

# Custom CSS with all fixes
st.markdown("""
<style>
    /* Force all text to be visible */
    p, li, span, div, h1, h2, h3, h4, h5, h6 {
        color: #2D3748 !important;
    }
    
    /* Bright background - peach/orange gradient */
    .stApp {
        background: linear-gradient(135deg, #FFE5B4 0%, #FFDAB9 50%, #FFC8A2 100%);
    }
    
    /* Header styling */
    .main-header {
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
    }
    
    .main-header h1 {
        font-size: 3rem;
        margin-bottom: 0.3rem;
        color: #1E3A8A !important;
        font-weight: 700;
    }
    
    .main-header p {
        color: #2D3748 !important;
        font-size: 1rem;
        margin-bottom: 1rem;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        justify-content: center;
        background: rgba(255, 255, 255, 0.7);
        padding: 0.4rem;
        border-radius: 40px;
        margin-bottom: 1.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 0.5rem 2rem;
        color: #1E3A8A !important;
        font-weight: 600;
        border-radius: 30px;
    }
    
    .stTabs [aria-selected="true"] {
        background: #1E3A8A !important;
        color: white !important;
    }
    
    /* REMOVE ALL UNWANTED BOXES */
    div[data-testid="stVerticalBlock"] > div {
        margin: 0 !important;
        padding: 0 !important;
        gap: 0 !important;
    }
    
    .element-container {
        margin: 0 !important;
        padding: 0 !important;
    }
    
    .stTextInput {
        margin-bottom: 0.5rem !important;
    }
    
    /* Question input */
    .stTextInput > div > div > input {
        background: white;
        border: 2px solid #1E3A8A;
        border-radius: 40px;
        padding: 0.9rem 1.5rem;
        color: #1A1A1A !important;
        font-size: 1rem;
    }
    
    /* Buttons - ALL BLUE */
    .stButton > button, .stDownloadButton > button {
        background: #1E3A8A !important;
        color: white !important;
        border: none !important;
        padding: 0.7rem 2rem !important;
        border-radius: 40px !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        width: 100% !important;
    }
    
    .stButton > button:hover, .stDownloadButton > button:hover {
        background: #2563EB !important;
    }
    
    /* Answer box */
    .answer-box {
        background: white;
        padding: 2rem;
        border-radius: 20px;
        border-left: 6px solid #1E3A8A;
        box-shadow: 0 4px 10px rgba(0,0,0,0.1);
        margin: 1.5rem 0;
    }
    
    .answer-box h3 {
        color: #1E3A8A !important;
        font-size: 1.5rem;
        margin-bottom: 1rem;
    }
    
    /* Source chips */
    .source-chip {
        display: inline-block;
        background: #DBEAFE;
        color: #1E3A8A !important;
        padding: 0.4rem 1.2rem;
        border-radius: 30px;
        font-size: 0.9rem;
        font-weight: 600;
        margin: 0.2rem;
    }
    
    /* FILE UPLOADER - COMPLETELY BLUE */
    .stFileUploader {
        margin: 0 !important;
        padding: 0 !important;
    }
    
    .stFileUploader > div {
        border: none !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    
    .stFileUploader > div > div {
        background: #1E3A8A !important;
        border: none !important;
        border-radius: 20px !important;
        padding: 2rem !important;
        margin: 0 !important;
    }
    
    /* All text inside uploader - white */
    .stFileUploader > div > div p,
    .stFileUploader > div > div span,
    .stFileUploader > div > div div {
        color: white !important;
    }
    
    /* Browse files button inside uploader */
    .stFileUploader button {
        background: white !important;
        color: #1E3A8A !important;
        border: 2px solid white !important;
        border-radius: 30px !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: 600 !important;
    }
    
    .stFileUploader button:hover {
        background: #F0F0F0 !important;
    }
    
    /* Summary box */
    .summary-box {
        background: white;
        padding: 2rem;
        border-radius: 20px;
        border-left: 6px solid #1E3A8A;
        box-shadow: 0 4px 10px rgba(0,0,0,0.1);
        margin: 1.5rem 0;
    }
    
    .summary-box h3 {
        color: #1E3A8A !important;
    }
    
    /* Success message */
    .stAlert {
        background: #DBEAFE !important;
        color: #1E3A8A !important;
        border: none !important;
        border-radius: 40px !important;
    }
    
    /* Remove all margins and padding */
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 1rem !important;
    }
    
    /* Disclaimer */
    .disclaimer {
        text-align: center;
        color: #2D3748 !important;
        font-size: 0.85rem;
        padding: 2rem 0 1rem 0;
        border-top: 2px solid #1E3A8A;
        margin-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Load environment variables
load_dotenv()

# Import local modules
from src.data_loader import DataLoader
from src.vector_store import VectorStoreManager
from src.query_engine import QueryEngine
from src.summarizer import CaseStudySummarizer
from src.document_processor import DocumentProcessor

# Initialize session state
if 'vector_store' not in st.session_state:
    st.session_state.vector_store = None
if 'query_engine' not in st.session_state:
    st.session_state.query_engine = None
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
if 'case_summary' not in st.session_state:
    st.session_state.case_summary = None

# Header
st.markdown("""
<div class="main-header">
    <h1>⚖️ Nyaya Sahayak</h1>
    <p>Indian Constitution • BNS • IPC</p>
</div>
""", unsafe_allow_html=True)

# Initialize data (hidden from user)
if not st.session_state.data_loaded:
    with st.spinner("✨ Loading legal knowledge..."):
        loader = DataLoader()
        chunks, metadata = loader.load_all()
        
        vector_store = VectorStoreManager()
        vector_store.create_index(chunks, metadata)
        
        query_engine = QueryEngine(
            os.getenv('GROQ_API_KEY'),
            vector_store
        )
        
        st.session_state.vector_store = vector_store
        st.session_state.query_engine = query_engine
        st.session_state.data_loaded = True

# Create tabs
tab1, tab2 = st.tabs(["🔍 Ask Question", "📄 Summarize Case"])

# Tab 1: Ask Question
with tab1:
    question = st.text_input(
        "",
        placeholder="e.g., Article 21 or Section 420",
        key="question_input",
        label_visibility="collapsed"
    )
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        ask_button = st.button("🔍 Ask Nyaya Sahayak", use_container_width=True)
    
    if ask_button and question:
        with st.spinner("🔍 Finding answer..."):
            answer_data = st.session_state.query_engine.answer(question)
        
        st.markdown('<div class="answer-box">', unsafe_allow_html=True)
        st.markdown("### 📝 Answer")
        st.markdown(answer_data['answer'])
        
        if answer_data['sources']:
            st.markdown("**Sources:**")
            sources_html = "".join([f'<span class="source-chip">📚 {source}</span>' for source in answer_data['sources']])
            st.markdown(sources_html, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    elif ask_button and not question:
        st.warning("Please enter a question.")

# Tab 2: Summarize Case
with tab2:
    uploaded_file = st.file_uploader(
        "",
        type=['pdf'],
        label_visibility="collapsed",
        help="Upload a judgment or case study for AI summarization"
    )
    
    if uploaded_file:
        st.success(f"✅ Selected: {uploaded_file.name}")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            summarize_button = st.button("📋 Generate Summary", use_container_width=True)
        
        if summarize_button:
            with st.spinner("📄 Analyzing case document..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    tmp_path = tmp_file.name
                
                doc_processor = DocumentProcessor()
                summarizer = CaseStudySummarizer(os.getenv('GROQ_API_KEY'))
                
                text = doc_processor.extract_text_from_pdf(tmp_path)
                summary = summarizer.summarize(text)
                
                st.session_state.case_summary = summary['summary']
                
                os.unlink(tmp_path)
    
    if st.session_state.case_summary:
        st.markdown('<div class="summary-box">', unsafe_allow_html=True)
        st.markdown(st.session_state.case_summary)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.download_button(
                label="📥 Download Summary",
                data=st.session_state.case_summary,
                file_name="case_summary.txt",
                mime="text/plain"
            )
        st.markdown('</div>', unsafe_allow_html=True)

# Disclaimer
st.markdown("""
<div class="disclaimer">
    📌 This AI assistant provides information based on legal documents. 
    Always verify with original sources for critical matters.
</div>
""", unsafe_allow_html=True)