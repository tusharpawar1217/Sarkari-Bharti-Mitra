"""
BharatGov AI - Hybrid Retriever

Combines dense (semantic) and sparse (BM25) retrieval for optimal results.
"""

from typing import List, Dict, Tuple, Optional
import numpy as np
from rank_bm25 import BM25Okapi
from loguru import logger

from app.config import settings
from app.core.chunking.vector_store import VectorStore
from app.core.chunking.embeddings import EmbeddingGenerator


class HybridRetriever:
    """
    Hybrid retriever combining dense and sparse retrieval.
    
    Strategies:
    - Dense: Semantic search using embeddings (FAISS)
    - Sparse: Keyword search using BM25
    - Hybrid: Weighted combination of both
    """
    
    def __init__(
        self,
        vector_store: VectorStore,
        embedding_generator: EmbeddingGenerator
    ):
        """
        Initialize hybrid retriever.
        
        Args:
            vector_store: Vector store for dense retrieval
            embedding_generator: Embedding generator for queries
        """
        self.vector_store = vector_store
        self.embedding_generator = embedding_generator
        self.bm25_index = None
        self.corpus_texts = []
        self.corpus_metadata = []
        
        # BM25 parameters
        self.bm25_k1 = settings.bm25_k1  # Term frequency saturation (1.2-2.0)
        self.bm25_b = settings.bm25_b    # Length normalization (0.75)
        
        logger.info("HybridRetriever initialized")
    
    def build_bm25_index(self, texts: List[str], metadata: List[Dict]):
        """
        Build BM25 index for sparse retrieval.
        
        Args:
            texts: List of document texts
            metadata: List of metadata dicts
        """
        logger.info(f"Building BM25 index for {len(texts)} documents...")
        
        self.corpus_texts = texts
        self.corpus_metadata = metadata
        
        # Tokenize for BM25
        tokenized_corpus = [text.lower().split() for text in texts]
        
        # Build BM25 index
        self.bm25_index = BM25Okapi(
            tokenized_corpus,
            k1=self.bm25_k1,
            b=self.bm25_b
        )
        
        logger.info("✅ BM25 index built")
    
    def retrieve_dense(
        self,
        query: str,
        k: int = 10,
        document_id: Optional[str] = None,
        min_score: float = 0.0
    ) -> List[Tuple[str, float, Dict]]:
        """
        Dense retrieval using semantic search.
        
        Args:
            query: Query text
            k: Number of results
            document_id: Filter by document
            min_score: Minimum similarity score
        
        Returns:
            List of (text, score, metadata) tuples
        """
        results = self.vector_store.search(
            query=query,
            k=k,
            document_id=document_id,
            min_score=min_score
        )
        
        logger.debug(f"Dense retrieval: {len(results)} results")
        return results
    
    def retrieve_sparse(
        self,
        query: str,
        k: int = 10,
        document_id: Optional[str] = None
    ) -> List[Tuple[str, float, Dict]]:
        """
        Sparse retrieval using BM25.
        
        Args:
            query: Query text
            k: Number of results
            document_id: Filter by document
        
        Returns:
            List of (text, score, metadata) tuples
        """
        if self.bm25_index is None:
            logger.warning("BM25 index not built, returning empty results")
            return []
        
        # Tokenize query
        tokenized_query = query.lower().split()
        
        # Get BM25 scores
        scores = self.bm25_index.get_scores(tokenized_query)
        
        # Get top-k indices
        top_indices = np.argsort(scores)[::-1][:k]
        
        # Filter by document_id if specified
        results = []
        for idx in top_indices:
            if idx >= len(self.corpus_texts):
                continue
            
            text = self.corpus_texts[idx]
            score = float(scores[idx])
            metadata = self.corpus_metadata[idx]
            
            # Filter by document_id
            if document_id and metadata.get('document_id') != document_id:
                continue
            
            if score > 0:  # Only return non-zero scores
                results.append((text, score, metadata))
        
        logger.debug(f"Sparse retrieval: {len(results)} results")
        return results
    
    def retrieve_hybrid(
        self,
        query: str,
        k: int = 10,
        document_id: Optional[str] = None,
        alpha: float = 0.5,
        min_score: float = 0.0
    ) -> List[Tuple[str, float, Dict]]:
        """
        Hybrid retrieval combining dense and sparse.
        
        Args:
            query: Query text
            k: Number of results
            document_id: Filter by document
            alpha: Weight for dense retrieval (0=sparse only, 1=dense only)
            min_score: Minimum combined score
        
        Returns:
            List of (text, score, metadata) tuples sorted by combined score
        """
        # Get dense results
        dense_results = self.retrieve_dense(
            query=query,
            k=k * 2,  # Get more for fusion
            document_id=document_id
        )
        
        # Get sparse results
        sparse_results = self.retrieve_sparse(
            query=query,
            k=k * 2,
            document_id=document_id
        )
        
        # Normalize scores to [0, 1]
        dense_scores = {text: score for text, score, _ in dense_results}
        sparse_scores = {text: score for text, score, _ in sparse_results}
        
        if dense_scores:
            max_dense = max(dense_scores.values())
            dense_scores = {k: v / max_dense for k, v in dense_scores.items()}
        
        if sparse_scores:
            max_sparse = max(sparse_scores.values())
            sparse_scores = {k: v / max_sparse for k, v in sparse_scores.items()}
        
        # Combine results with reciprocal rank fusion
        combined_results = {}
        all_texts = set(dense_scores.keys()) | set(sparse_scores.keys())
        
        for text in all_texts:
            dense_score = dense_scores.get(text, 0.0)
            sparse_score = sparse_scores.get(text, 0.0)
            
            # Weighted combination
            combined_score = alpha * dense_score + (1 - alpha) * sparse_score
            
            # Get metadata (prefer dense result)
            metadata = None
            for t, s, m in dense_results:
                if t == text:
                    metadata = m
                    break
            
            if metadata is None:
                for t, s, m in sparse_results:
                    if t == text:
                        metadata = m
                        break
            
            if metadata and combined_score >= min_score:
                combined_results[text] = (combined_score, metadata)
        
        # Sort by score and take top-k
        sorted_results = sorted(
            combined_results.items(),
            key=lambda x: x[1][0],
            reverse=True
        )[:k]
        
        results = [
            (text, score, metadata)
            for text, (score, metadata) in sorted_results
        ]
        
        logger.info(f"Hybrid retrieval: {len(results)} results (alpha={alpha})")
        return results
    
    def retrieve(
        self,
        query: str,
        k: int = 5,
        document_id: Optional[str] = None,
        method: str = None
    ) -> List[Tuple[str, float, Dict]]:
        """
        Retrieve relevant chunks using configured method.
        
        Args:
            query: Query text
            k: Number of results
            document_id: Filter by document
            method: Retrieval method (dense/sparse/hybrid)
        
        Returns:
            List of (text, score, metadata) tuples
        """
        method = method or settings.retrieval_method
        
        if method == "dense":
            return self.retrieve_dense(query, k, document_id)
        elif method == "sparse":
            return self.retrieve_sparse(query, k, document_id)
        elif method == "hybrid":
            return self.retrieve_hybrid(query, k, document_id)
        else:
            logger.warning(f"Unknown method '{method}', using hybrid")
            return self.retrieve_hybrid(query, k, document_id)
    
    def multi_query_retrieve(
        self,
        queries: List[str],
        k: int = 5,
        document_id: Optional[str] = None,
        method: str = None
    ) -> List[Tuple[str, float, Dict]]:
        """
        Retrieve using multiple query variations and merge results.
        
        Args:
            queries: List of query variations
            k: Number of results
            document_id: Filter by document
            method: Retrieval method
        
        Returns:
            Merged and deduplicated results
        """
        all_results = {}
        
        for query in queries:
            results = self.retrieve(
                query=query,
                k=k,
                document_id=document_id,
                method=method
            )
            
            # Merge results, keeping highest score for duplicates
            for text, score, metadata in results:
                if text not in all_results or score > all_results[text][0]:
                    all_results[text] = (score, metadata)
        
        # Sort and return top-k
        sorted_results = sorted(
            all_results.items(),
            key=lambda x: x[1][0],
            reverse=True
        )[:k]
        
        results = [
            (text, score, metadata)
            for text, (score, metadata) in sorted_results
        ]
        
        logger.info(f"Multi-query retrieval: {len(results)} results from {len(queries)} queries")
        return results
