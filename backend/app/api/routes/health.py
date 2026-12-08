"""
BharatGov AI - Health Check Routes

Simple health check endpoints for monitoring.
"""

from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.models.schemas import HealthResponse
from app.core.database import get_db_session
from app.config import settings


router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check(db: AsyncSession = Depends(get_db_session)):
    """
    Health check endpoint.
    
    Returns application status and connectivity information.
    """
    # Check database connection
    database_connected = False
    try:
        await db.execute(text("SELECT 1"))
        database_connected = True
    except Exception:
        pass
    
    # Check vector DB (placeholder - will implement later)
    vector_db_initialized = True
    
    return HealthResponse(
        status="healthy" if database_connected else "degraded",
        version="1.0.0",
        timestamp=datetime.utcnow(),
        database_connected=database_connected,
        vector_db_initialized=vector_db_initialized,
        llm_provider=settings.llm_provider
    )


@router.get("/ping")
async def ping():
    """Simple ping endpoint."""
    return {"message": "pong", "timestamp": datetime.utcnow()}
