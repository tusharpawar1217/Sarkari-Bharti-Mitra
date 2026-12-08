"""
BharatGov AI - Semantic Chunking Module

Intelligent document chunking for RAG with multilingual support.
"""

from .chunker import SemanticChunker
from .embeddings import EmbeddingGenerator

__all__ = ["SemanticChunker", "EmbeddingGenerator"]
