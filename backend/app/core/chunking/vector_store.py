"""
BharatGov AI - Vector Store

FAISS-based vector database for semantic search.
"""

import os
import pickle
from typing import List, Tuple, Dict, Optional
import numpy as np
import faiss
from loguru import logger

from app.config import settings
from .embeddings import EmbeddingGenerator


class VectorStore:
    """
    FAISS vector store for similarity search.
    
    Features:
    - Fast similarity search
    - Persistent storage
    - Metadata management
    - Batch operations
    """
    
    def __init__(
        self,
        embedding_generator: EmbeddingGenerator,
        index_path: Optional[str] = None
    ):
        """
        Initialize vector store.
        
        Args:
            embedding_generator: Embedding generator instance
            index_path: Path to save/load index
        """
        self.embedding_generator = embedding_generator
        self.dimension = embedding_generator.dimension
        self.index_path = index_path or os.path.join(
            settings.vector_db_path,
            "faiss_index.bin"
        )
        self.metadata_path = self.index_path.replace(".bin", "_metadata.pkl")
        
        # Initialize FAISS index
        self.index = None
        self.metadata = []  # List of metadata dicts for each vector
        self.id_to_index = {}  # Map document_id to index positions
        
        # Create index directory
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        
        # Try to load existing index
        if os.path.exists(self.index_path):
            self.load()
        else:
            self._create_index()
    
    def _create_index(self):
        """Create a new FAISS index."""
        logger.info(f"Creating new FAISS index (dimension={self.dimension})")
        
        # Use IndexFlatIP for inner product (cosine similarity with normalized vectors)
        self.index = faiss.IndexFlatIP(self.dimension)
        
        logger.info("✅ FAISS index created")
    
    def add(
        self,
        texts: List[str],
        metadata: List[Dict],
        document_id: str
    ):
        """
        Add texts to the vector store.
        
        Args:
            texts: List of text chunks
            metadata: List of metadata dicts (one per chunk)
            document_id: Document identifier
        """
        if not texts:
            return
        
        logger.info(f"Adding {len(texts)} chunks for document {document_id}")
        
        # Generate embeddings
        embeddings = self.embedding_generator.encode(texts)
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Get starting index
        start_idx = self.index.ntotal
        
        # Add to FAISS index
        self.index.add(embeddings.astype('float32'))
        
        # Store metadata
        for i, meta in enumerate(metadata):
            meta_with_id = meta.copy()
            meta_with_id['document_id'] = document_id
            meta_with_id['text'] = texts[i]
            self.metadata.append(meta_with_id)
        
        # Update ID mapping
        if document_id not in self.id_to_index:
            self.id_to_index[document_id] = []
        
        self.id_to_index[document_id].extend(
            range(start_idx, start_idx + len(texts))
        )
        
        logger.info(
            f"✅ Added {len(texts)} vectors. "
            f"Total vectors: {self.index.ntotal}"
        )
    
    def search(
        self,
        query: str,
        k: int = 5,
        document_id: Optional[str] = None,
        min_score: float = 0.0
    ) -> List[Tuple[str, float, Dict]]:
        """
        Search for similar chunks.
        
        Args:
            query: Query text
            k: Number of results to return
            document_id: Optional filter by document ID
            min_score: Minimum similarity score
        
        Returns:
            List of (text, score, metadata) tuples
        """
        if self.index.ntotal == 0:
            logger.warning("Index is empty")
            return []
        
        # Generate query embedding
        query_embedding = self.embedding_generator.encode_single(query)
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        
        # Normalize
        faiss.normalize_L2(query_embedding)
        
        # Search
        if document_id:
            # Filter by document ID
            indices = self.id_to_index.get(document_id, [])
            if not indices:
                return []
            
            # Search within document vectors
            selector = faiss.IDSelectorArray(len(indices), np.array(indices, dtype='int64'))
            distances, result_indices = self.index.search(query_embedding, k)
            
            # Filter results
            results = []
            for dist, idx in zip(distances[0], result_indices[0]):
                if idx in indices and dist >= min_score:
                    meta = self.metadata[idx]
                    results.append((meta['text'], float(dist), meta))
            
            return results
        
        else:
            # Search all vectors
            distances, indices = self.index.search(query_embedding, k)
            
            results = []
            for dist, idx in zip(distances[0], indices[0]):
                if idx >= 0 and dist >= min_score:
                    meta = self.metadata[idx]
                    results.append((meta['text'], float(dist), meta))
            
            return results
    
    def delete_document(self, document_id: str):
        """
        Delete all vectors for a document.
        
        Note: FAISS doesn't support efficient deletion, so we rebuild the index.
        
        Args:
            document_id: Document ID to delete
        """
        if document_id not in self.id_to_index:
            logger.warning(f"Document {document_id} not found in index")
            return
        
        logger.info(f"Deleting document {document_id}")
        
        # Get indices to keep
        indices_to_delete = set(self.id_to_index[document_id])
        indices_to_keep = [
            i for i in range(len(self.metadata))
            if i not in indices_to_delete
        ]
        
        if not indices_to_keep:
            # Empty index
            self._create_index()
            self.metadata = []
            self.id_to_index = {}
            return
        
        # Rebuild index with remaining vectors
        old_metadata = self.metadata
        self._create_index()
        self.metadata = []
        self.id_to_index = {}
        
        # Re-add remaining documents
        doc_texts = {}
        doc_metadata = {}
        
        for idx in indices_to_keep:
            meta = old_metadata[idx]
            doc_id = meta['document_id']
            
            if doc_id not in doc_texts:
                doc_texts[doc_id] = []
                doc_metadata[doc_id] = []
            
            doc_texts[doc_id].append(meta['text'])
            doc_metadata[doc_id].append(meta)
        
        # Re-add each document
        for doc_id in doc_texts:
            self.add(doc_texts[doc_id], doc_metadata[doc_id], doc_id)
        
        logger.info(f"✅ Document {document_id} deleted")
    
    def save(self):
        """Save index and metadata to disk."""
        if self.index is None or self.index.ntotal == 0:
            logger.warning("Index is empty, skipping save")
            return
        
        # Save FAISS index
        faiss.write_index(self.index, self.index_path)
        
        # Save metadata
        with open(self.metadata_path, 'wb') as f:
            pickle.dump({
                'metadata': self.metadata,
                'id_to_index': self.id_to_index
            }, f)
        
        logger.info(
            f"✅ Index saved: {self.index_path} "
            f"({self.index.ntotal} vectors)"
        )
    
    def load(self):
        """Load index and metadata from disk."""
        if not os.path.exists(self.index_path):
            logger.warning(f"Index file not found: {self.index_path}")
            self._create_index()
            return
        
        try:
            # Load FAISS index
            self.index = faiss.read_index(self.index_path)
            
            # Load metadata
            if os.path.exists(self.metadata_path):
                with open(self.metadata_path, 'rb') as f:
                    data = pickle.load(f)
                    self.metadata = data['metadata']
                    self.id_to_index = data['id_to_index']
            
            logger.info(
                f"✅ Index loaded: {self.index_path} "
                f"({self.index.ntotal} vectors)"
            )
        
        except Exception as e:
            logger.error(f"❌ Failed to load index: {e}")
            self._create_index()
    
    def get_stats(self) -> Dict:
        """
        Get vector store statistics.
        
        Returns:
            Statistics dictionary
        """
        return {
            "total_vectors": self.index.ntotal if self.index else 0,
            "dimension": self.dimension,
            "num_documents": len(self.id_to_index),
            "index_path": self.index_path,
            "index_size_mb": (
                os.path.getsize(self.index_path) / (1024 * 1024)
                if os.path.exists(self.index_path) else 0
            )
        }
