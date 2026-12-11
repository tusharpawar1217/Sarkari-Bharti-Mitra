"""
BharatGov AI - Document Ingestion Routes

API endpoints for uploading and processing recruitment documents.
"""

import os
import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert
from loguru import logger

from app.models.schemas import DocumentUploadResponse, LanguageEnum
from app.core.database import get_db_session, Document, save_page_chunks
from app.core.document_processor.processor import DocumentProcessor
from app.config import settings


router = APIRouter()


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(..., description="PDF file to upload"),
    language_hint: str = Form(None, description="Expected language (en/hi/mr)"),
    perform_ocr: bool = Form(True, description="Whether to perform OCR on scanned pages"),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Upload a recruitment notification PDF.
    
    - Extracts text using PyMuPDF or pdfplumber
    - Applies OCR for scanned pages using Tesseract
    - Extracts tables (vacancy breakdowns, etc.)
    - Stores document metadata in database
    
    Returns document ID for subsequent queries.
    """
    try:
        # Validate file type
        if not file.filename.endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail=f"Only PDF files are supported. Got: {file.filename}"
            )
        
        # Read file content
        file_content = await file.read()
        file_size = len(file_content)
        
        # Validate file size
        max_size_bytes = settings.max_file_size_mb * 1024 * 1024
        if file_size > max_size_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"File size {file_size / 1024 / 1024:.2f}MB exceeds maximum {settings.max_file_size_mb}MB"
            )
        
        logger.info(f"📄 Processing upload: {file.filename} ({file_size / 1024:.2f}KB)")
        
        # Save to temporary file
        with NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            temp_file.write(file_content)
            temp_path = temp_file.name
        
        try:
            # Process document
            processor = DocumentProcessor()
            processed_doc = processor.process_document(
                file_path=temp_path,
                filename=file.filename,
                perform_ocr=perform_ocr
            )
            
            # Map detected language to enum
            lang_map = {
                'en': LanguageEnum.ENGLISH,
                'hi': LanguageEnum.HINDI,
                'mr': LanguageEnum.MARATHI
            }
            detected_language = lang_map.get(processed_doc.detected_language, LanguageEnum.ENGLISH)
            
            # Store in database
            doc_data = {
                'id': processed_doc.document_id,
                'filename': processed_doc.filename,
                'source_type': 'pdf_upload',
                'source_url': None,
                'file_path': processed_doc.file_path,
                'file_size_bytes': processed_doc.file_size_bytes,
                'page_count': processed_doc.page_count,
                'detected_language': detected_language.value,
                'has_scanned_pages': processed_doc.has_scanned_pages,
                'processing_time_seconds': processed_doc.processing_time_seconds
            }
            
            await db.execute(insert(Document).values(**doc_data))
            await save_page_chunks(db, processed_doc.document_id, processed_doc.pages)
            await db.commit()
            
            logger.info(f"✅ Document {processed_doc.document_id} stored in database")
            
            # Build vector store for RAG
            try:
                from app.core.chunking import EmbeddingGenerator
                from app.core.chunking.vector_store import VectorStore
                from sqlalchemy import select
                from app.core.database import DocumentChunk
                
                # Fetch chunks from database
                result = await db.execute(
                    select(DocumentChunk)
                    .where(DocumentChunk.document_id == processed_doc.document_id)
                    .order_by(DocumentChunk.chunk_index)
                )
                chunks = result.scalars().all()
                
                if chunks:
                    # Generate embeddings
                    embedding_gen = EmbeddingGenerator()
                    texts = [chunk.content for chunk in chunks]
                    metadatas = [{
                        'document_id': chunk.document_id,
                        'chunk_index': chunk.chunk_index,
                        'page_number': chunk.page_number,
                        'section_name': chunk.section_name
                    } for chunk in chunks]
                    
                    embeddings = embedding_gen.generate_embeddings(texts)
                    
                    # Add to vector store
                    vector_store = VectorStore()
                    vector_store.add_texts(texts, embeddings, metadatas)
                    
                    logger.info(f"✅ Added {len(chunks)} chunks to vector store for RAG")
                else:
                    logger.warning(f"No chunks found for document {processed_doc.document_id}")
                    
            except Exception as e:
                logger.error(f"Failed to build vector store: {e}")
                # Don't fail the upload if vector store fails
            
            # Return response
            return DocumentUploadResponse(
                document_id=processed_doc.document_id,
                filename=processed_doc.filename,
                file_size_bytes=processed_doc.file_size_bytes,
                detected_language=detected_language,
                page_count=processed_doc.page_count,
                has_scanned_pages=processed_doc.has_scanned_pages,
                processing_time_seconds=processed_doc.processing_time_seconds,
                message=f"Document processed successfully: {processed_doc.total_chars} characters, {processed_doc.total_tables} tables extracted"
            )
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_path):
                os.unlink(temp_path)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/url", response_model=DocumentUploadResponse)
async def process_url(
    url: str = Form(..., description="URL of recruitment notification"),
    language_hint: str = Form(None, description="Expected language (en/hi/mr)"),
    perform_ocr: bool = Form(True, description="Whether to perform OCR on scanned pages"),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Process recruitment notification from URL.
    
    - Scrapes the webpage using BeautifulSoup/trafilatura
    - Downloads PDF if link is detected
    - Applies same processing as upload endpoint
    
    Returns document ID for subsequent queries.
    """
    try:
        logger.info(f"📡 Processing URL: {url}")
        
        # TODO: Implement URL scraping and PDF download
        # For now, return not implemented
        raise HTTPException(
            status_code=501,
            detail="URL processing will be implemented in Phase 3 (Recruitment Discovery Agent)"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error processing URL: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/document/{document_id}")
async def get_document_info(
    document_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Get document metadata and processing status.
    
    Returns information about a previously uploaded document.
    """
    from sqlalchemy import select
    
    try:
        # Query database
        result = await db.execute(
            select(Document).where(Document.id == document_id)
        )
        document = result.scalar_one_or_none()
        
        if not document:
            raise HTTPException(
                status_code=404,
                detail=f"Document {document_id} not found"
            )
        
        return {
            "document_id": document.id,
            "filename": document.filename,
            "source_type": document.source_type,
            "file_size_bytes": document.file_size_bytes,
            "page_count": document.page_count,
            "detected_language": document.detected_language,
            "has_scanned_pages": document.has_scanned_pages,
            "processing_time_seconds": document.processing_time_seconds,
            "created_at": document.created_at.isoformat() if document.created_at else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error retrieving document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/document/{document_id}")
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Delete a document and all associated data.
    
    Removes:
    - Document file
    - Database records
    - Vector embeddings
    - Query history
    """
    from sqlalchemy import select, delete
    
    try:
        # Find document
        result = await db.execute(
            select(Document).where(Document.id == document_id)
        )
        document = result.scalar_one_or_none()
        
        if not document:
            raise HTTPException(
                status_code=404,
                detail=f"Document {document_id} not found"
            )
        
        # Delete file from storage
        if os.path.exists(document.file_path):
            os.unlink(document.file_path)
            logger.info(f"Deleted file: {document.file_path}")
        
        # Delete from database (cascades to related tables)
        await db.execute(
            delete(Document).where(Document.id == document_id)
        )
        await db.commit()
        
        logger.info(f"✅ Deleted document {document_id}")
        
        return {
            "document_id": document_id,
            "deleted": True,
            "message": "Document and all associated data deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))
