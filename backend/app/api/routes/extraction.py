"""
BharatGov AI - Structured Extraction Routes

API endpoints for extracting structured information from recruitment notices.
"""

import asyncio
from pathlib import Path

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert
from loguru import logger

from app.models.schemas import RecruitmentExtraction
from app.core.database import (
    get_db_session,
    Document,
    DocumentChunk,
    Extraction,
    save_page_chunks,
)
from app.core.document_processor.processor import DocumentProcessor
from app.core.extraction import extract_recruitment_data


router = APIRouter()
_BACKEND_DIR = Path(__file__).resolve().parents[3]


def _resolve_document_path(file_path: str) -> Path:
    """Resolve stored document path even if the server cwd differs."""
    path = Path(file_path)
    if path.is_file():
        return path
    backend_relative = _BACKEND_DIR / file_path
    if backend_relative.is_file():
        return backend_relative
    return path


async def _load_document_text(document: Document, db: AsyncSession) -> str:
    """Load extracted document text from DB chunks, or re-process the stored PDF."""
    chunk_result = await db.execute(
        select(DocumentChunk)
        .where(DocumentChunk.document_id == document.id)
        .order_by(DocumentChunk.chunk_index.asc())
    )
    chunks = chunk_result.scalars().all()
    chunk_texts = [c.content.strip() for c in chunks if c.content and c.content.strip()]

    if chunk_texts:
        return "\n\n".join(chunk_texts)

    # Re-process stored PDF when chunks were not saved (e.g. earlier upload or prior OCR failure)
    resolved_path = _resolve_document_path(document.file_path)
    if not resolved_path.is_file():
        raise HTTPException(
            status_code=404,
            detail=f"Stored PDF file not found for document {document.id}",
        )

    logger.info(f"Re-processing stored PDF for {document.id}: {resolved_path}")
    processor = DocumentProcessor()
    processed_doc = await asyncio.to_thread(
        processor.process_document,
        str(resolved_path),
        document.filename,
        True,
        document.id,
        False,
    )

    page_texts = await save_page_chunks(db, document.id, processed_doc.pages)
    if processed_doc.detected_language and page_texts:
        document.detected_language = processed_doc.detected_language
    await db.commit()

    return "\n\n".join(page_texts)


@router.post("/extract/{document_id}", response_model=RecruitmentExtraction)
async def extract_structured_data(
    document_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Extract structured information from recruitment notification.
    
    Extracts:
    - Organization and advertisement number
    - Post names and vacancy breakdown by category
    - Educational qualification requirements
    - Age limits and category-wise relaxations
    - Application fees
    - Important dates (application, exam, results)
    - Selection process stages
    - Official links
    
    Uses LLM with Pydantic schema validation and retry on failure.
    """
    try:
        logger.info(f"📊 Extracting structured data for document {document_id}")
        
        # Check if extraction already exists
        result = await db.execute(
            select(Extraction).where(Extraction.document_id == document_id).order_by(Extraction.id.desc())
        )
        existing_extraction = result.scalar_one_or_none()
        
        if existing_extraction:
            logger.info(f"✅ Returning cached extraction for {document_id}")
            # Return cached extraction
            return RecruitmentExtraction(**existing_extraction.extraction_data)
        
        # Get document
        result = await db.execute(
            select(Document).where(Document.id == document_id)
        )
        document = result.scalar_one_or_none()
        
        if not document:
            raise HTTPException(
                status_code=404,
                detail=f"Document {document_id} not found"
            )
        
        document_text = await _load_document_text(document, db)
        if not document_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text could be extracted from this PDF. Please verify OCR/Tesseract configuration or upload a clearer PDF."
            )

        extraction = await asyncio.to_thread(
            extract_recruitment_data,
            document_text,
            document_id,
            None,
        )

        if not extraction:
            raise HTTPException(
                status_code=500,
                detail="Failed to extract structured data from the document"
            )

        # Store in database (use mode="json" so datetime/HttpUrl serialize cleanly)
        extraction_data = {
            'document_id': document_id,
            'extraction_data': extraction.model_dump(mode="json"),
            'confidence_score': extraction.confidence_score
        }
        await db.execute(insert(Extraction).values(**extraction_data))
        await db.commit()

        logger.info(f"✅ Structured extraction completed for {document_id}")
        return extraction
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error extracting data: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/extract/{document_id}", response_model=RecruitmentExtraction)
async def get_extracted_data(
    document_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get previously extracted structured data.
    
    Returns cached extraction results if available.
    """
    try:
        result = await db.execute(
            select(Extraction)
            .where(Extraction.document_id == document_id)
            .order_by(Extraction.id.desc())
        )
        existing_extraction = result.scalar_one_or_none()
        if not existing_extraction:
            raise HTTPException(
                status_code=404,
                detail=f"No extraction found for document {document_id}"
            )
        return RecruitmentExtraction(**existing_extraction.extraction_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error retrieving extraction: {e}")
        raise HTTPException(status_code=500, detail=str(e))
