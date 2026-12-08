"""
BharatGov AI - Embedding Generator

Multilingual embeddings using sentence-transformers with FAISS indexing.
"""

import os
import pickle
from typing import List, Dict, Tuple, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from loguru import logger

from app.config import settings


class EmbeddingGenerator:
    """
    Generate embeddings for text chunks with multilingual support.
    
    Uses sentence-transformers with multilingual models optimized for
    English, Hindi, and Marathi.
    """
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        cache_dir: Optional[str] = None
    ):
        """
        Initialize embedding generator.
        
        Args:
            model_name: Sentence transformer model name
            cache_dir: Directory to cache models
        """
        self.model_name = model_name or settings.embedding_model
        self.cache_dir = cache_dir or os.path.join(
            settings.vector_db_path,
            "models"
        )
        self.dimension = settings.embedding_dimension
        
        logger.info(f"Initializing embedding model: {self.model_name}")
        
        try:
            # Load sentence transformer model
            self.model = SentenceTransformer(
                self.model_name,
                cache_folder=self.cache_dir
            )
            logger.info(f"✅ Model loaded: {self.model_name}")
            
            # Verify dimension
            test_embedding = self.model.encode("test", convert_to_numpy=True)
            actual_dim = len(test_embedding)
            if actual_dim != self.dimension:
                logger.warning(
                    f"Model dimension {actual_dim} != configured {self.dimension}. "
                    f"Using actual dimension."
                )
                self.dimension = actual_dim
            
        except Exception as e:
            logger.error(f"❌ Failed to load embedding model: {e}")
            raise
    
    def encode(
        self,
        texts: List[str],
        batch_size: int = 32,
        show_progress: bool = False,
        normalize: bool = True
    ) -> np.ndarray:
        """
        Generate embeddings for a list of texts.
        
        Args:
            texts: List of text strings
            batch_size: Batch size for encoding
            show_progress: Show progress bar
            normalize: Normalize embeddings to unit length
        
        Returns:
            numpy array of shape (num_texts, embedding_dim)
        """
        if not texts:
            return np.array([])
        
        logger.info(f"Encoding {len(texts)} texts...")
        
        try:
            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                show_progress_bar=show_progress,
                convert_to_numpy=True,
                normalize_embeddings=normalize
            )
            
            logger.info(f"✅ Generated embeddings: shape={embeddings.shape}")
            return embeddings
            
        except Exception as e:
            logger.error(f"❌ Encoding failed: {e}")
            raise
    
    def encode_single(self, text: str, normalize: bool = True) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text string
            normalize: Normalize embedding to unit length
        
        Returns:
            numpy array of shape (embedding_dim,)
        """
        return self.encode([text], normalize=normalize)[0]
    
    def encode_queries(
        self,
        queries: List[str],
        normalize: bool = True
    ) -> np.ndarray:
        """
        Encode queries (may use different encoding for some models).
        
        Args:
            queries: List of query strings
            normalize: Normalize embeddings
        
        Returns:
            numpy array of embeddings
        """
        # For most models, query encoding is same as document encoding
        # Can be customized for models with separate query encoders
        return self.encode(queries, normalize=normalize)
    
    def compute_similarity(
        self,
        embedding1: np.ndarray,
        embedding2: np.ndarray
    ) -> float:
        """
        Compute cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding
            embedding2: Second embedding
        
        Returns:
            Cosine similarity score (0-1)
        """
        # Normalize if not already normalized
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)
        
        if norm1 > 0:
            embedding1 = embedding1 / norm1
        if norm2 > 0:
            embedding2 = embedding2 / norm2
        
        # Cosine similarity
        similarity = np.dot(embedding1, embedding2)
        
        # Ensure in range [0, 1]
        similarity = max(0.0, min(1.0, (similarity + 1) / 2))
        
        return float(similarity)
    
    def batch_similarity(
        self,
        query_embedding: np.ndarray,
        document_embeddings: np.ndarray
    ) -> np.ndarray:
        """
        Compute similarity between a query and multiple documents.
        
        Args:
            query_embedding: Query embedding (1D array)
            document_embeddings: Document embeddings (2D array)
        
        Returns:
            Similarity scores (1D array)
        """
        # Normalize
        query_norm = query_embedding / (np.linalg.norm(query_embedding) + 1e-10)
        
        doc_norms = np.linalg.norm(document_embeddings, axis=1, keepdims=True)
        docs_normalized = document_embeddings / (doc_norms + 1e-10)
        
        # Dot product
        similarities = np.dot(docs_normalized, query_norm)
        
        # Scale to [0, 1]
        similarities = (similarities + 1) / 2
        
        return similarities
    
    def get_model_info(self) -> Dict:
        """
        Get model information.
        
        Returns:
            Dictionary with model details
        """
        return {
            "model_name": self.model_name,
            "embedding_dimension": self.dimension,
            "max_seq_length": self.model.max_seq_length,
            "cache_dir": self.cache_dir
        }
    
    def save_embeddings(
        self,
        embeddings: np.ndarray,
        filepath: str
    ):
        """
        Save embeddings to disk.
        
        Args:
            embeddings: numpy array of embeddings
            filepath: Path to save file
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'wb') as f:
            pickle.dump(embeddings, f)
        
        logger.info(f"✅ Embeddings saved to {filepath}")
    
    def load_embeddings(self, filepath: str) -> np.ndarray:
        """
        Load embeddings from disk.
        
        Args:
            filepath: Path to embeddings file
        
        Returns:
            numpy array of embeddings
        """
        with open(filepath, 'rb') as f:
            embeddings = pickle.load(f)
        
        logger.info(f"✅ Embeddings loaded from {filepath}")
        return embeddings


class MultilingualEmbeddings:
    """
    Wrapper for handling multilingual embeddings with language-specific optimization.
    """
    
    def __init__(self):
        """Initialize multilingual embedding system."""
        # Primary model (multilingual)
        self.primary_generator = EmbeddingGenerator(
            model_name=settings.embedding_model
        )
        
        # Optional: Language-specific models
        self.marathi_model = None
        if settings.enable_marathi_support and settings.marathi_embeddings:
            try:
                self.marathi_model = SentenceTransformer(
                    settings.marathi_embeddings
                )
                logger.info("✅ Marathi-specific model loaded")
            except:
                logger.warning("⚠️  Marathi model unavailable, using primary")
    
    def encode(
        self,
        texts: List[str],
        language: str = "en"
    ) -> np.ndarray:
        """
        Encode texts with language-aware model selection.
        
        Args:
            texts: List of texts
            language: Language code (en/hi/mr)
        
        Returns:
            numpy array of embeddings
        """
        # Use language-specific model if available
        if language == "mr" and self.marathi_model:
            logger.info("Using Marathi-specific embeddings")
            embeddings = self.marathi_model.encode(
                texts,
                convert_to_numpy=True,
                normalize_embeddings=True
            )
        else:
            # Use primary multilingual model
            embeddings = self.primary_generator.encode(texts)
        
        return embeddings
