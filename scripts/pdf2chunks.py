#!/usr/bin/env python3
"""
PDF to Chunks Pipeline for Saudi Student Counselor Chatbot
Processes PDFs into searchable chunks with metadata for RAG system
"""

import os
import json
import hashlib
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import csv

import pdfminer.high_level
import pdfminer.layout
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
import langdetect
from langdetect import DetectorFactory
DetectorFactory.seed = 0  # For consistent language detection

class PDFProcessor:
    def __init__(self, data_dir: str = "./data", output_dir: str = "./chunks"):
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Text splitter configuration
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        # Language detection patterns
        self.arabic_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')
        
    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """Extract text from PDF using pdfminer"""
        try:
            text = pdfminer.high_level.extract_text(str(pdf_path))
            return text.strip()
        except Exception as e:
            print(f"Error extracting text from {pdf_path}: {e}")
            return ""
    
    def detect_language(self, text: str) -> str:
        """Detect language with fallback to Arabic character detection"""
        try:
            # Try langdetect first
            lang = langdetect.detect(text[:1000])  # Use first 1000 chars for speed
            if lang in ['ar', 'fa', 'ur']:
                return 'ar'
            elif lang in ['en']:
                return 'en'
        except:
            pass
        
        # Fallback: check for Arabic characters
        arabic_chars = len(self.arabic_pattern.findall(text[:1000]))
        total_chars = len(text[:1000])
        
        if arabic_chars / max(total_chars, 1) > 0.1:  # 10% threshold
            return 'ar'
        return 'en'
    
    def parse_filename_metadata(self, filename: str) -> Dict[str, str]:
        """Parse metadata from filename convention"""
        parts = filename.replace('.pdf', '').split('_')
        
        if len(parts) >= 4:
            lang = parts[0]
            source = parts[1]
            category = parts[2]
            version = parts[3]
        else:
            # Fallback parsing
            lang = 'en'
            source = 'unknown'
            category = 'unknown'
            version = 'v1'
        
        return {
            'language': lang,
            'source': source,
            'category': category,
            'version': version
        }
    
    def create_chunk_metadata(self, chunk: str, doc_metadata: Dict[str, str], 
                            chunk_index: int, file_path: Path) -> Dict[str, Any]:
        """Create comprehensive metadata for each chunk"""
        chunk_hash = hashlib.md5(chunk.encode()).hexdigest()
        
        return {
            'id': f"{doc_metadata['source']}_{chunk_index}_{chunk_hash[:8]}",
            'source': doc_metadata['source'],
            'category': doc_metadata['category'],
            'language': doc_metadata['language'],
            'version': doc_metadata['version'],
            'filename': file_path.name,
            'chunk_index': chunk_index,
            'chunk_hash': chunk_hash,
            'text_length': len(chunk),
            'processed_at': datetime.utcnow().isoformat()
        }
    
    def process_pdf(self, pdf_path: Path) -> List[Dict[str, Any]]:
        """Process a single PDF file into chunks with metadata"""
        print(f"Processing: {pdf_path}")
        
        # Extract text
        text = self.extract_text_from_pdf(pdf_path)
        if not text:
            print(f"No text extracted from {pdf_path}")
            return []
        
        # Parse filename metadata
        filename_metadata = self.parse_filename_metadata(pdf_path.name)
        
        # Detect language from content
        detected_lang = self.detect_language(text)
        filename_metadata['language'] = detected_lang
        
        # Split into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Create chunk documents with metadata
        chunk_docs = []
        for i, chunk in enumerate(chunks):
            if len(chunk.strip()) < 50:  # Skip very short chunks
                continue
                
            metadata = self.create_chunk_metadata(chunk, filename_metadata, i, pdf_path)
            chunk_docs.append({
                'text': chunk.strip(),
                'metadata': metadata
            })
        
        print(f"Created {len(chunk_docs)} chunks from {pdf_path}")
        return chunk_docs
    
    def save_chunks(self, chunks: List[Dict[str, Any]], output_file: Path):
        """Save chunks to JSON file"""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, ensure_ascii=False, indent=2)
    
    def create_metadata_csv(self, all_chunks: List[Dict[str, Any]]):
        """Create CSV metadata file for all processed documents"""
        csv_file = self.output_dir / "chunks_metadata.csv"
        
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'id', 'source', 'category', 'language', 'version', 'filename',
                'chunk_index', 'chunk_hash', 'text_length', 'processed_at'
            ])
            writer.writeheader()
            
            for chunk in all_chunks:
                writer.writerow(chunk['metadata'])
    
    def process_all_pdfs(self):
        """Process all PDFs in the data directory"""
        all_chunks = []
        
        # Find all PDF files
        pdf_files = list(self.data_dir.rglob("*.pdf"))
        print(f"Found {len(pdf_files)} PDF files to process")
        
        for pdf_path in pdf_files:
            try:
                chunks = self.process_pdf(pdf_path)
                all_chunks.extend(chunks)
                
                # Save individual file chunks
                output_file = self.output_dir / f"{pdf_path.stem}_chunks.json"
                self.save_chunks(chunks, output_file)
                
            except Exception as e:
                print(f"Error processing {pdf_path}: {e}")
                continue
        
        # Save combined chunks
        combined_file = self.output_dir / "all_chunks.json"
        self.save_chunks(all_chunks, combined_file)
        
        # Create metadata CSV
        self.create_metadata_csv(all_chunks)
        
        print(f"Processing complete. Total chunks: {len(all_chunks)}")
        print(f"Output files saved to: {self.output_dir}")

def main():
    """Main execution function"""
    processor = PDFProcessor()
    processor.process_all_pdfs()

if __name__ == "__main__":
    main() 