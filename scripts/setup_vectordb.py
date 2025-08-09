#!/usr/bin/env python3
"""
Vector Database Setup for Saudi Student Counselor Chatbot
Uses Chroma with instructor-xl embeddings for RAG system
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any
import chromadb
from chromadb.config import Settings
from instructor_embedder import InstructorEmbedder
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VectorDBSetup:
    def __init__(self, chunks_dir: str = "./chunks", vectordb_dir: str = "./vectordb"):
        self.chunks_dir = Path(chunks_dir)
        self.vectordb_dir = Path(vectordb_dir)
        self.vectordb_dir.mkdir(exist_ok=True)
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=str(self.vectordb_dir),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Initialize instructor embedder
        self.embedder = InstructorEmbedder(
            model_name="hkunlp/instructor-xl",
            device="cpu"  # Use GPU if available: "cuda"
        )
        
        # Collection name
        self.collection_name = "saudi_counselor_chunks"
        
    def load_chunks(self) -> List[Dict[str, Any]]:
        """Load all chunks from JSON files"""
        all_chunks = []
        
        # Load combined chunks file if it exists
        combined_file = self.chunks_dir / "all_chunks.json"
        if combined_file.exists():
            with open(combined_file, 'r', encoding='utf-8') as f:
                all_chunks = json.load(f)
            logger.info(f"Loaded {len(all_chunks)} chunks from combined file")
        else:
            # Load individual chunk files
            chunk_files = list(self.chunks_dir.glob("*_chunks.json"))
            for chunk_file in chunk_files:
                with open(chunk_file, 'r', encoding='utf-8') as f:
                    chunks = json.load(f)
                    all_chunks.extend(chunks)
            logger.info(f"Loaded {len(all_chunks)} chunks from {len(chunk_files)} files")
        
        return all_chunks
    
    def create_embeddings(self, chunks: List[Dict[str, Any]]) -> List[List[float]]:
        """Create embeddings for all chunks"""
        logger.info("Creating embeddings...")
        
        # Prepare texts for embedding
        texts = [chunk['text'] for chunk in chunks]
        
        # Create embeddings with instruction
        instruction = "Represent the Saudi mental health counseling document for retrieval:"
        embeddings = self.embedder.encode([instruction + text for text in texts])
        
        logger.info(f"Created {len(embeddings)} embeddings")
        return embeddings.tolist()
    
    def setup_collection(self):
        """Set up ChromaDB collection with proper configuration"""
        try:
            # Delete existing collection if it exists
            try:
                self.client.delete_collection(self.collection_name)
                logger.info(f"Deleted existing collection: {self.collection_name}")
            except:
                pass
            
            # Create new collection
            collection = self.client.create_collection(
                name=self.collection_name,
                metadata={
                    "hnsw:space": "cosine",
                    "hnsw:construction_ef": 128,
                    "hnsw:search_ef": 64,
                    "hnsw:m": 16
                }
            )
            
            logger.info(f"Created collection: {self.collection_name}")
            return collection
            
        except Exception as e:
            logger.error(f"Error setting up collection: {e}")
            raise
    
    def populate_collection(self, chunks: List[Dict[str, Any]], embeddings: List[List[float]]):
        """Populate the collection with chunks and embeddings"""
        collection = self.setup_collection()
        
        # Prepare data for insertion
        ids = [chunk['metadata']['id'] for chunk in chunks]
        documents = [chunk['text'] for chunk in chunks]
        metadatas = [chunk['metadata'] for chunk in chunks]
        
        # Insert in batches to avoid memory issues
        batch_size = 1000
        for i in range(0, len(chunks), batch_size):
            end_idx = min(i + batch_size, len(chunks))
            
            batch_ids = ids[i:end_idx]
            batch_docs = documents[i:end_idx]
            batch_embeddings = embeddings[i:end_idx]
            batch_metadatas = metadatas[i:end_idx]
            
            collection.add(
                ids=batch_ids,
                documents=batch_docs,
                embeddings=batch_embeddings,
                metadatas=batch_metadatas
            )
            
            logger.info(f"Inserted batch {i//batch_size + 1}/{(len(chunks)-1)//batch_size + 1}")
        
        logger.info(f"Successfully populated collection with {len(chunks)} documents")
    
    def create_indexes(self):
        """Create additional indexes for efficient querying"""
        collection = self.client.get_collection(self.collection_name)
        
        # Create indexes on metadata fields
        try:
            collection.create_index("source")
            collection.create_index("category")
            collection.create_index("language")
            logger.info("Created metadata indexes")
        except Exception as e:
            logger.warning(f"Could not create indexes: {e}")
    
    def test_retrieval(self):
        """Test retrieval functionality"""
        collection = self.client.get_collection(self.collection_name)
        
        # Test queries
        test_queries = [
            "كيف أتعامل مع القلق؟",  # Arabic
            "How to deal with anxiety?",  # English
            "أفكار انتحارية",  # Crisis term in Arabic
            "suicidal thoughts"  # Crisis term in English
        ]
        
        logger.info("Testing retrieval...")
        for query in test_queries:
            results = collection.query(
                query_texts=[query],
                n_results=3,
                include=["documents", "metadatas", "distances"]
            )
            
            logger.info(f"Query: {query}")
            for i, (doc, metadata, distance) in enumerate(zip(
                results['documents'][0], 
                results['metadatas'][0], 
                results['distances'][0]
            )):
                logger.info(f"  Result {i+1}: {doc[:100]}... (distance: {distance:.3f})")
    
    def get_collection_stats(self):
        """Get statistics about the collection"""
        collection = self.client.get_collection(self.collection_name)
        count = collection.count()
        
        logger.info(f"Collection statistics:")
        logger.info(f"  Total documents: {count}")
        
        # Get sample metadata
        results = collection.get(limit=1)
        if results['metadatas']:
            sample_metadata = results['metadatas'][0]
            logger.info(f"  Sample metadata fields: {list(sample_metadata.keys())}")
    
    def setup_vectordb(self):
        """Complete vector database setup"""
        logger.info("Starting vector database setup...")
        
        # Load chunks
        chunks = self.load_chunks()
        if not chunks:
            logger.error("No chunks found. Run pdf2chunks.py first.")
            return
        
        # Create embeddings
        embeddings = self.create_embeddings(chunks)
        
        # Populate collection
        self.populate_collection(chunks, embeddings)
        
        # Create indexes
        self.create_indexes()
        
        # Test retrieval
        self.test_retrieval()
        
        # Get statistics
        self.get_collection_stats()
        
        logger.info("Vector database setup complete!")

def main():
    """Main execution function"""
    setup = VectorDBSetup()
    setup.setup_vectordb()

if __name__ == "__main__":
    main() 