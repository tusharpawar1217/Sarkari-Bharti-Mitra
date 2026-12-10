"""
BharatGov AI - Structured Extraction Routes

API endpoints for extracting structured information from recruitment notices.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from loguru import logger

from app.models.schemas import RecruitmentExtraction
from app.core.database import get_db_session, Document, Extraction
from sqlalchemy import insert
from app.core.extraction import extract_recruitment_data


router = APIRouter()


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
        
        # TODO: Load document content and sections
        # For now, return a placeholder error
        raise HTTPException(
            status_code=501,
            detail="Structured extraction requires document content loading (Task #5 in progress)"
        )
        
        # This will be implemented once we can load stored document data:
        # document_text = load_document_text(document.file_path)
        # sections = load_document_sections(document_id)
        # 
        # extraction = extract_recruitment_data(
        #     document_text=document_text,
        #     document_id=document_id,
        #     sections=sections
        # )
        # 
        # if not extraction:
        #     raise HTTPException(
        #         status_code=500,
        #         detail="Failed to extract structured data"
        #     )
        # 
        # # Store in database
        # extraction_data = {
        #     'document_id': document_id,
        #     'extraction_data': extraction.dict(),
        #     'confidence_score': extraction.confidence_score
        # }
        # await db.execute(insert(Extraction).values(**extraction_data))
        # await db.commit()
        # 
        # return extraction
        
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
        # TODO: Retrieve from database
        raise HTTPException(
            status_code=404,
            detail=f"No extraction found for document {document_id}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error retrieving extraction: {e}")
        raise HTTPException(status_code=500, detail=str(e))
