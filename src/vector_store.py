import os
import pickle
import re
from typing import List, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import streamlit as st

class VectorStoreManager:
    """Manages embeddings and FAISS vector store"""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self.index = None
        self.chunks = []
        self.metadata = []
        
    def load_model(self):
        """Lazy load the model"""
        if self.model is None:
            with st.spinner("Loading AI model..."):
                self.model = SentenceTransformer(self.model_name)
    
    def create_index(self, chunks: List[str], metadata: List[dict]):
        """Create FAISS index from chunks"""
        self.chunks = chunks
        self.metadata = metadata
        self.load_model()
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        status_text.text("Processing legal documents...")
        
        # Generate embeddings in batches
        batch_size = 32
        all_embeddings = []
        
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i+batch_size]
            batch_embeddings = self.model.encode(batch, show_progress_bar=False)
            all_embeddings.append(batch_embeddings)
            progress = min((i + batch_size) / len(chunks), 1.0)
            progress_bar.progress(progress)
        
        embeddings = np.vstack(all_embeddings) if len(all_embeddings) > 1 else all_embeddings[0]
        
        # Create FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings.astype('float32'))
        
        status_text.text(f"✅ Ready! Loaded {len(chunks)} legal sections")
    
    def search(self, query: str, k: int = 5) -> List[Tuple[str, float, dict]]:
        """Search for relevant chunks"""
        self.load_model()
        
        # Extract numbers for exact matching
        numbers = re.findall(r'\d+', query)
        
        # Check for exact section matches first
        if numbers and ('section' in query.lower() or 'article' in query.lower()):
            section_num = numbers[0]
            exact_matches = []
            
            for i, meta in enumerate(self.metadata):
                if meta.get('section_num') == section_num:
                    # Boost score for exact match
                    exact_matches.append((
                        self.chunks[i],
                        0.99,
                        meta
                    ))
            
            if exact_matches:
                return exact_matches
        
        # Semantic search
        query_embedding = self.model.encode([query])
        distances, indices = self.index.search(query_embedding.astype('float32'), k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.chunks):
                similarity = 1 / (1 + distances[0][i])
                results.append((
                    self.chunks[idx],
                    float(similarity),
                    self.metadata[idx]
                ))
        
        return results
    
    def save(self, path: str = "models/vector_store"):
        """Save index to disk"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        faiss.write_index(self.index, f"{path}.faiss")
        with open(f"{path}.pkl", 'wb') as f:
            pickle.dump({
                'chunks': self.chunks,
                'metadata': self.metadata,
                'model_name': self.model_name
            }, f)
    
    def load(self, path: str = "models/vector_store") -> bool:
        """Load index from disk"""
        try:
            if not os.path.exists(f"{path}.faiss"):
                return False
            self.index = faiss.read_index(f"{path}.faiss")
            with open(f"{path}.pkl", 'rb') as f:
                data = pickle.load(f)
                self.chunks = data['chunks']
                self.metadata = data['metadata']
                self.model_name = data['model_name']
            return True
        except:
            return False