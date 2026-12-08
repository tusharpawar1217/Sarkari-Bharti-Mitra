"""
BharatGov AI - Chat Routes

API endpoints for Q&A with recruitment documents using RAG pipeline.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from loguru import logger
import time

from app.models.schemas import ChatRequest, ChatResponse, LanguageEnum, Citation
from app.core.database import get_db_session, Document, Query
from app.core.chunking import EmbeddingGenerator
from app.core.chunking.vector_store import VectorStore
from app.core.extraction.llm_client import LLMClient
from app.core.retrieval import HybridRetriever, Reranker, RAGPipeline
from app.config import settings


router = APIRouter()

# Initialize RAG components (singleton pattern)
_embedding_generator = None
_vector_store = None
_llm_client = None
_retriever = None
_reranker = None
_rag_pipeline = None


def get_rag_pipeline() -> RAGPipeline:
    """Get or initialize RAG pipeline."""
    global _embedding_generator, _vector_store, _llm_client, _retriever, _reranker, _rag_pipeline
    
    if _rag_pipeline is None:
        logger.info("Initializing RAG pipeline...")
        
        # Initialize components
        _embedding_generator = EmbeddingGenerator()
        _vector_store = VectorStore(_embedding_generator)
        _llm_client = LLMClient()
        _retriever = HybridRetriever(_vector_store, _embedding_generator)
        
        try:
            _reranker = Reranker()
        except Exception as e:
            logger.warning(f"Reranker not available: {e}")
            _reranker = None
        
        _rag_pipeline = RAGPipeline(_retriever, _llm_client, _reranker)
        
        logger.info("✅ RAG pipeline initialized")
    
    return _rag_pipeline


@router.post("/ask", response_model=ChatResponse)
async def ask_question(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Ask a question about a recruitment notification using RAG.
    
    Process:
    1. Detect question language
    2. Retrieve relevant document chunks (hybrid search + reranking)
    3. Generate answer using LLM with citations
    4. Verify answer is grounded in retrieved text
    5. Return answer with page-level citations
    
    Example questions:
    - "What is the age limit for this post?"
    - "Am I eligible if I have a B.E. in Computer Science?"
    - "What documents do I need for OBC category?"
    - "माझं वय २७ वर्षे आहे. मी या पदासाठी पात्र आहे का?" (Marathi)
    """
    start_time = time.time()
    
    try:
        logger.info(f"Processing question for document {request.document_id}: {request.question[:100]}...")
        
        # Verify document exists
        result = await db.execute(
            select(Document).where(Document.id == request.document_id)
        )
        document = result.scalar_one_or_none()
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Get RAG pipeline
        rag_pipeline = get_rag_pipeline()
        
        # Generate answer with RAG
        rag_response = rag_pipeline.answer_question(
            question=request.question,
            document_id=request.document_id,
            language=request.language,
            conversation_history=request.conversation_history
        )
        
        # Convert citations to API format
        api_citations = [
            Citation(
                page_number=cite.page_number or 0,
                section=cite.section,
                quoted_text=cite.text,
                confidence=cite.score
            )
            for cite in rag_response.citations
        ]
        
        # Save query to database
        try:
            query = Query(
                document_id=request.document_id,
                question=request.question,
                question_language=request.language,
                answer=rag_response.answer,
                answer_language=request.language,
                citations=[cite.dict() for cite in api_citations],
                confidence_score=rag_response.confidence_score,
                abstained=rag_response.abstained,
                processing_time_seconds=rag_response.processing_time_seconds
            )
            db.add(query)
            await db.commit()
        except Exception as e:
            logger.warning(f"Failed to save query to database: {e}")
        
        processing_time = time.time() - start_time
        
        logger.info(
            f"✅ Question answered: confidence={rag_response.confidence_score:.2f}, "
            f"citations={len(api_citations)}, time={processing_time:.2f}s"
        )
        
        return ChatResponse(
            answer=rag_response.answer,
            citations=api_citations,
            confidence_score=rag_response.confidence_score,
            abstained=rag_response.abstained,
            detected_language=request.language,
            answer_language=request.language,
            processing_time_seconds=processing_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error processing question: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{document_id}")
async def get_query_history(
    document_id: str,
    limit: int = 50,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get query history for a document.
    
    Returns previous questions and answers for reference.
    """
    # TODO: Implement query history retrieval
    return {
        "document_id": document_id,
        "queries": [],
        "message": "Query history will be implemented in Phase 2"
    }
