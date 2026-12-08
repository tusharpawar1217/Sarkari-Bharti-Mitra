"""
BharatGov AI - Semantic Chunker

Intelligent document chunking with section awareness and size optimization.
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from loguru import logger

from app.config import settings


@dataclass
class Chunk:
    """Represents a document chunk."""
    content: str
    chunk_index: int
    page_number: Optional[int] = None
    section_name: Optional[str] = None
    char_count: int = 0
    word_count: int = 0
    metadata: Dict = None
    
    def __post_init__(self):
        """Calculate statistics after initialization."""
        if not self.char_count:
            self.char_count = len(self.content)
        if not self.word_count:
            self.word_count = len(self.content.split())
        if self.metadata is None:
            self.metadata = {}


class SemanticChunker:
    """
    Semantic chunker for recruitment documents.
    
    Features:
    - Section-aware chunking
    - Sentence boundary preservation
    - Paragraph grouping
    - Overlap for context continuity
    - Size optimization
    """
    
    def __init__(
        self,
        chunk_size: int = None,
        chunk_overlap: int = None,
        min_chunk_size: int = None,
    ):
        """
        Initialize semantic chunker.
        
        Args:
            chunk_size: Target chunk size in characters
            chunk_overlap: Overlap between chunks in characters
            min_chunk_size: Minimum chunk size (discard smaller chunks)
        """
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap
        self.min_chunk_size = min_chunk_size or settings.min_chunk_size
        
        # Sentence boundary patterns
        self.sentence_endings = r'[।॥.!?]\s+'
        
        logger.info(
            f"SemanticChunker initialized: "
            f"chunk_size={self.chunk_size}, "
            f"overlap={self.chunk_overlap}, "
            f"min_size={self.min_chunk_size}"
        )
    
    def chunk_document(
        self,
        text: str,
        sections: Optional[Dict[str, str]] = None,
        page_numbers: Optional[Dict[int, str]] = None
    ) -> List[Chunk]:
        """
        Chunk a document into semantic units.
        
        Args:
            text: Full document text
            sections: Optional dict of {section_name: section_text}
            page_numbers: Optional dict of {page_num: page_text}
        
        Returns:
            List of Chunk objects
        """
        logger.info(f"Starting document chunking (text_length={len(text)})")
        
        chunks = []
        
        # Strategy 1: Section-based chunking (preferred)
        if sections:
            logger.info(f"Using section-based chunking ({len(sections)} sections)")
            for section_name, section_text in sections.items():
                section_chunks = self._chunk_text(
                    section_text,
                    section_name=section_name
                )
                chunks.extend(section_chunks)
        
        # Strategy 2: Full-text chunking
        else:
            logger.info("Using full-text chunking")
            chunks = self._chunk_text(text)
        
        # Assign chunk indices
        for idx, chunk in enumerate(chunks):
            chunk.chunk_index = idx
        
        logger.info(f"Document chunked into {len(chunks)} chunks")
        
        return chunks
    
    def _chunk_text(
        self,
        text: str,
        section_name: Optional[str] = None,
        page_number: Optional[int] = None
    ) -> List[Chunk]:
        """
        Chunk a text into semantic units.
        
        Args:
            text: Text to chunk
            section_name: Optional section name
            page_number: Optional page number
        
        Returns:
            List of Chunk objects
        """
        # Clean text
        text = text.strip()
        
        if len(text) < self.min_chunk_size:
            # Text too small, return as single chunk
            return [Chunk(
                content=text,
                chunk_index=0,
                section_name=section_name,
                page_number=page_number
            )]
        
        # Split into sentences
        sentences = self._split_into_sentences(text)
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            # Check if adding this sentence exceeds chunk size
            if current_length + sentence_length > self.chunk_size and current_chunk:
                # Create chunk from accumulated sentences
                chunk_text = " ".join(current_chunk)
                chunks.append(Chunk(
                    content=chunk_text,
                    chunk_index=len(chunks),
                    section_name=section_name,
                    page_number=page_number
                ))
                
                # Start new chunk with overlap
                overlap_sentences = self._get_overlap_sentences(
                    current_chunk,
                    self.chunk_overlap
                )
                current_chunk = overlap_sentences
                current_length = sum(len(s) for s in overlap_sentences)
            
            # Add sentence to current chunk
            current_chunk.append(sentence)
            current_length += sentence_length
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            if len(chunk_text) >= self.min_chunk_size:
                chunks.append(Chunk(
                    content=chunk_text,
                    chunk_index=len(chunks),
                    section_name=section_name,
                    page_number=page_number
                ))
        
        return chunks
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences.
        
        Handles:
        - English periods (.)
        - Devanagari purna viram (।)
        - Double danda (॥)
        
        Args:
            text: Text to split
        
        Returns:
            List of sentences
        """
        # Split by sentence boundaries
        sentences = re.split(self.sentence_endings, text)
        
        # Clean and filter
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def _get_overlap_sentences(
        self,
        sentences: List[str],
        overlap_size: int
    ) -> List[str]:
        """
        Get sentences for overlap context.
        
        Args:
            sentences: List of sentences
            overlap_size: Desired overlap size in characters
        
        Returns:
            List of sentences for overlap
        """
        overlap_sentences = []
        overlap_length = 0
        
        # Take sentences from end until we reach overlap size
        for sentence in reversed(sentences):
            if overlap_length >= overlap_size:
                break
            overlap_sentences.insert(0, sentence)
            overlap_length += len(sentence)
        
        return overlap_sentences
    
    def chunk_by_paragraphs(self, text: str) -> List[Chunk]:
        """
        Chunk text by paragraphs (alternative strategy).
        
        Args:
            text: Text to chunk
        
        Returns:
            List of Chunk objects
        """
        # Split by double newlines
        paragraphs = text.split('\n\n')
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            para_length = len(para)
            
            if current_length + para_length > self.chunk_size and current_chunk:
                # Create chunk
                chunk_text = "\n\n".join(current_chunk)
                chunks.append(Chunk(
                    content=chunk_text,
                    chunk_index=len(chunks)
                ))
                current_chunk = []
                current_length = 0
            
            current_chunk.append(para)
            current_length += para_length
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = "\n\n".join(current_chunk)
            if len(chunk_text) >= self.min_chunk_size:
                chunks.append(Chunk(
                    content=chunk_text,
                    chunk_index=len(chunks)
                ))
        
        return chunks
    
    def get_statistics(self, chunks: List[Chunk]) -> Dict:
        """
        Get chunking statistics.
        
        Args:
            chunks: List of chunks
        
        Returns:
            Statistics dictionary
        """
        if not chunks:
            return {
                "num_chunks": 0,
                "total_chars": 0,
                "total_words": 0,
                "avg_chunk_size": 0,
                "min_chunk_size": 0,
                "max_chunk_size": 0
            }
        
        char_counts = [chunk.char_count for chunk in chunks]
        word_counts = [chunk.word_count for chunk in chunks]
        
        return {
            "num_chunks": len(chunks),
            "total_chars": sum(char_counts),
            "total_words": sum(word_counts),
            "avg_chunk_size": sum(char_counts) / len(chunks),
            "min_chunk_size": min(char_counts),
            "max_chunk_size": max(char_counts),
            "avg_words_per_chunk": sum(word_counts) / len(chunks)
        }
