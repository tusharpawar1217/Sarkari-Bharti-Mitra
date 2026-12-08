"""
BharatGov AI - RAG Pipeline

Complete RAG pipeline with retrieval, reranking, and answer generation.
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from loguru import logger

from app.config import settings
from app.core.extraction.llm_client import LLMClient
from .retriever import HybridRetriever
from .reranker import Reranker


@dataclass
class Citation:
    """Citation from retrieved document."""
    text: str
    page_number: Optional[int]
    section: Optional[str]
    score: float
    chunk_index: int


@dataclass
class RAGResponse:
    """RAG pipeline response with answer and citations."""
    answer: str
    citations: List[Citation]
    retrieved_chunks: int
    confidence_score: float
    abstained: bool = False
    processing_time_seconds: float = 0.0


class RAGPipeline:
    """
    Complete RAG pipeline for question answering.
    
    Flow:
    1. Query expansion (optional)
    2. Hybrid retrieval (dense + sparse)
    3. Reranking
    4. Context construction
    5. LLM generation with citations
    6. Answer validation
    """
    
    def __init__(
        self,
        retriever: HybridRetriever,
        llm_client: LLMClient,
        reranker: Optional[Reranker] = None
    ):
        """
        Initialize RAG pipeline.
        
        Args:
            retriever: Hybrid retriever
            llm_client: LLM client for generation
            reranker: Optional reranker
        """
        self.retriever = retriever
        self.llm_client = llm_client
        self.reranker = reranker
        
        # Configuration
        self.retrieval_top_k = settings.retrieval_top_k
        self.rerank_top_k = settings.rerank_top_k
        self.abstain_threshold = settings.abstain_confidence_threshold
        
        logger.info("RAGPipeline initialized")
    
    def answer_question(
        self,
        question: str,
        document_id: Optional[str] = None,
        language: str = "en",
        conversation_history: Optional[List[Dict]] = None
    ) -> RAGResponse:
        """
        Answer a question using RAG.
        
        Args:
            question: User question
            document_id: Filter by document
            language: Question language (en/hi/mr)
            conversation_history: Previous messages
        
        Returns:
            RAGResponse with answer and citations
        """
        import time
        start_time = time.time()
        
        logger.info(f"Answering question: '{question[:50]}...' (lang={language})")
        
        # Step 1: Retrieve relevant chunks
        retrieved = self.retriever.retrieve(
            query=question,
            k=self.retrieval_top_k,
            document_id=document_id
        )
        
        if not retrieved:
            logger.warning("No relevant chunks retrieved")
            return RAGResponse(
                answer="I couldn't find relevant information to answer your question.",
                citations=[],
                retrieved_chunks=0,
                confidence_score=0.0,
                abstained=True,
                processing_time_seconds=time.time() - start_time
            )
        
        logger.info(f"Retrieved {len(retrieved)} chunks")
        
        # Step 2: Rerank if available
        if self.reranker:
            retrieved = self.reranker.rerank(
                query=question,
                results=retrieved,
                top_k=self.rerank_top_k
            )
            logger.info(f"Reranked to top-{len(retrieved)} chunks")
        
        # Step 3: Construct context
        context = self._build_context(retrieved)
        
        # Step 4: Generate answer
        answer, confidence = self._generate_answer(
            question=question,
            context=context,
            language=language,
            conversation_history=conversation_history
        )
        
        # Step 5: Extract citations
        citations = self._extract_citations(retrieved)
        
        # Step 6: Check if should abstain
        abstained = confidence < self.abstain_threshold
        if abstained:
            answer = (
                "I'm not confident enough to answer this question. "
                "The information might not be in the document, or the question "
                "might be ambiguous. Please rephrase or ask something else."
            )
        
        processing_time = time.time() - start_time
        
        logger.info(
            f"✅ Answer generated: {len(answer)} chars, "
            f"confidence={confidence:.2f}, abstained={abstained}, "
            f"time={processing_time:.2f}s"
        )
        
        return RAGResponse(
            answer=answer,
            citations=citations,
            retrieved_chunks=len(retrieved),
            confidence_score=confidence,
            abstained=abstained,
            processing_time_seconds=processing_time
        )
    
    def _build_context(self, retrieved: List[Tuple[str, float, Dict]]) -> str:
        """
        Build context string from retrieved chunks.
        
        Args:
            retrieved: Retrieved (text, score, metadata) tuples
        
        Returns:
            Formatted context string
        """
        context_parts = []
        
        for i, (text, score, metadata) in enumerate(retrieved):
            section = metadata.get('section_name', '')
            page = metadata.get('page_number', '')
            
            # Format: [1] (Section: Eligibility, Page: 5): <text>
            citation_ref = f"[{i+1}]"
            section_info = f" (Section: {section}" if section else " ("
            page_info = f", Page: {page}" if page else ""
            
            context_parts.append(
                f"{citation_ref}{section_info}{page_info}): {text}"
            )
        
        context = "\n\n".join(context_parts)
        return context
    
    def _generate_answer(
        self,
        question: str,
        context: str,
        language: str,
        conversation_history: Optional[List[Dict]] = None
    ) -> Tuple[str, float]:
        """
        Generate answer using LLM.
        
        Args:
            question: User question
            context: Retrieved context
            language: Response language
            conversation_history: Previous messages
        
        Returns:
            (answer, confidence_score)
        """
        # Build prompt
        prompt = self._build_rag_prompt(
            question=question,
            context=context,
            language=language,
            conversation_history=conversation_history
        )
        
        # Generate
        try:
            response = self.llm_client.generate(
                prompt=prompt,
                temperature=0.1,  # Low temperature for factual answers
                max_tokens=800
            )
            
            # Extract answer and confidence
            answer = response.strip()
            
            # Simple confidence heuristic
            confidence = self._estimate_confidence(answer, context)
            
            return answer, confidence
            
        except Exception as e:
            logger.error(f"❌ Answer generation failed: {e}")
            return "An error occurred while generating the answer.", 0.0
    
    def _build_rag_prompt(
        self,
        question: str,
        context: str,
        language: str,
        conversation_history: Optional[List[Dict]] = None
    ) -> str:
        """
        Build RAG prompt with context and question.
        
        Args:
            question: User question
            context: Retrieved context
            language: Response language
            conversation_history: Previous messages
        
        Returns:
            Complete prompt string
        """
        lang_instructions = {
            "en": "Answer in English.",
            "hi": "उत्तर हिंदी में दें।",
            "mr": "उत्तर मराठीत द्या।"
        }
        
        lang_instruction = lang_instructions.get(language, lang_instructions["en"])
        
        prompt = f"""You are an expert assistant for Indian government recruitment information.

Context from recruitment document (with citations [1], [2], etc.):
{context}

Question: {question}

Instructions:
1. Answer the question using ONLY the information provided in the context above
2. Reference the citation numbers [1], [2], etc. in your answer to show sources
3. If the answer is not in the context, say "I cannot find this information in the document"
4. Be precise and quote exact numbers, dates, and requirements when available
5. {lang_instruction}
6. Keep the answer concise but complete

Answer:"""
        
        return prompt
    
    def _estimate_confidence(self, answer: str, context: str) -> float:
        """
        Estimate confidence in the answer.
        
        Simple heuristic based on:
        - Answer length
        - Presence of citations
        - Specific numbers/dates
        - Abstention phrases
        
        Args:
            answer: Generated answer
            context: Context used
        
        Returns:
            Confidence score (0-1)
        """
        confidence = 0.5  # Base confidence
        
        # Check for abstention phrases
        abstention_phrases = [
            "cannot find", "not in the document", "not available",
            "not mentioned", "unclear", "insufficient information"
        ]
        
        answer_lower = answer.lower()
        if any(phrase in answer_lower for phrase in abstention_phrases):
            return 0.3
        
        # Boost for citations
        if "[1]" in answer or "[2]" in answer:
            confidence += 0.2
        
        # Boost for specific information (numbers, dates)
        import re
        if re.search(r'\d{1,2}/\d{1,2}/\d{4}', answer):  # Dates
            confidence += 0.1
        if re.search(r'\d+%', answer):  # Percentages
            confidence += 0.05
        if re.search(r'₹\s*\d+', answer):  # Amounts
            confidence += 0.05
        
        # Cap at 1.0
        confidence = min(1.0, confidence)
        
        return confidence
    
    def _extract_citations(
        self,
        retrieved: List[Tuple[str, float, Dict]]
    ) -> List[Citation]:
        """
        Extract citations from retrieved chunks.
        
        Args:
            retrieved: Retrieved (text, score, metadata) tuples
        
        Returns:
            List of Citation objects
        """
        citations = []
        
        for i, (text, score, metadata) in enumerate(retrieved):
            citation = Citation(
                text=text[:200] + "..." if len(text) > 200 else text,
                page_number=metadata.get('page_number'),
                section=metadata.get('section_name'),
                score=score,
                chunk_index=i
            )
            citations.append(citation)
        
        return citations
