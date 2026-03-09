import pandas as pd
import os
from typing import List, Dict, Tuple
import streamlit as st

class DataLoader:
    """Load and process structured legal datasets from CSV files"""
    
    def __init__(self, data_folder: str = "data"):
        self.data_folder = data_folder
    
    def load_constitution(self) -> List[Dict]:
        """Load Constitution of India dataset"""
        file_path = os.path.join(self.data_folder, "Constitution Of India.csv")
        
        if not os.path.exists(file_path):
            st.error(f"❌ Constitution dataset not found. Please place 'Constitution Of India.csv' in the data folder.")
            return []
        
        df = pd.read_csv(file_path)
        documents = []
        
        for _, row in df.iterrows():
            # Handle different possible column names
            article_num = None
            content = None
            
            # Try to identify article number and content columns
            for col in df.columns:
                col_lower = col.lower()
                if 'article' in col_lower or 'art' in col_lower:
                    article_num = str(row[col])
                if 'text' in col_lower or 'description' in col_lower or 'content' in col_lower:
                    content = str(row[col]) if pd.notna(row[col]) else ""
            
            if article_num and content and content.strip():
                documents.append({
                    'type': 'constitution',
                    'section_num': article_num,
                    'content': f"Article {article_num}: {content}",
                    'metadata': {
                        'document': 'Constitution of India',
                        'article': article_num
                    }
                })
        
        return documents
    
    def load_bns(self) -> List[Dict]:
        """Load Bharatiya Nyaya Sanhita dataset"""
        file_path = os.path.join(self.data_folder, "bns_sections.csv")
        
        if not os.path.exists(file_path):
            st.error(f"❌ BNS dataset not found. Please place 'bns_sections.csv' in the data folder.")
            return []
        
        df = pd.read_csv(file_path)
        documents = []
        
        for _, row in df.iterrows():
            section = str(row.get('Section', ''))
            section_name = str(row.get('Section_name', ''))
            description = str(row.get('Description', ''))
            chapter = str(row.get('Chapter', ''))
            chapter_name = str(row.get('Chapter_name', ''))
            
            if section and description and description.strip():
                content = f"BNS Section {section}: {section_name}\n\n{description}\n\n[Chapter {chapter}: {chapter_name}]"
                
                documents.append({
                    'type': 'bns',
                    'section_num': section,
                    'content': content,
                    'metadata': {
                        'document': 'Bharatiya Nyaya Sanhita, 2023',
                        'section': section,
                        'section_name': section_name,
                        'chapter': chapter,
                        'chapter_name': chapter_name
                    }
                })
        
        return documents
    
    def load_all(self) -> Tuple[List[str], List[dict]]:
        """Load all datasets and return chunks with metadata"""
        all_docs = []
        
        # Load Constitution
        constitution_docs = self.load_constitution()
        all_docs.extend(constitution_docs)
        
        # Load BNS
        bns_docs = self.load_bns()
        all_docs.extend(bns_docs)
        
        # Prepare chunks and metadata
        chunks = []
        metadata = []
        
        for doc in all_docs:
            chunks.append(doc['content'])
            metadata.append({
                'type': doc['type'],
                'section_num': doc.get('section_num', ''),
                'metadata': doc['metadata']
            })
        
        return chunks, metadata
    
    def get_stats(self) -> dict:
        """Get statistics about loaded data"""
        chunks, metadata = self.load_all()
        return {
            'total_chunks': len(chunks),
            'constitution': len([m for m in metadata if m['type'] == 'constitution']),
            'bns': len([m for m in metadata if m['type'] == 'bns'])
        }