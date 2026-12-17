"""
BharatGov AI - Main FastAPI Application

Entry point for the multilingual government recruitment intelligence platform.
"""

import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.config import settings
from app.api.routes import ingestion, chat, extraction, eligibility, health, jobs, reports, quiz, auth, users, admin
from app.core.database import init_db, close_db
from app.utils.logging import setup_logging


# Setup logging
setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("🚀 Starting BharatGov AI application...")
    logger.info(f"Environment: {'Production' if settings.is_production else 'Development'}")
    logger.info(f"LLM Provider: {settings.llm_provider}")
    logger.info(f"Vector DB: {settings.vector_db_type}")
    
    # Create necessary directories
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.temp_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.document_storage_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.vector_db_path).mkdir(parents=True, exist_ok=True)
    Path("./logs").mkdir(parents=True, exist_ok=True)
    
    # Initialize database
    await init_db()
    
    logger.info("✅ Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down BharatGov AI application...")
    await close_db()
    logger.info("✅ Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="BharatGov AI",
    description="Multilingual Government Recruitment Intelligence Platform",
    version="1.0.0",
    docs_url="/docs" if settings.development_mode else None,
    redoc_url="/redoc" if settings.development_mode else None,
    lifespan=lifespan
)


# =============================================================================
# Middleware Configuration
# =============================================================================

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GZip Compression
app.add_middleware(GZipMiddleware, minimum_size=1000)


# =============================================================================
# Exception Handlers
# =============================================================================

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle ValueError exceptions."""
    logger.error(f"ValueError: {str(exc)}")
    return JSONResponse(
        status_code=400,
        content={"error": "Bad Request", "detail": str(exc)}
    )


@app.exception_handler(FileNotFoundError)
async def file_not_found_handler(request: Request, exc: FileNotFoundError):
    """Handle FileNotFoundError exceptions."""
    logger.error(f"FileNotFoundError: {str(exc)}")
    return JSONResponse(
        status_code=404,
        content={"error": "Not Found", "detail": "The requested file was not found"}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger.exception(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": "An unexpected error occurred" if settings.is_production else str(exc)
        }
    )


# =============================================================================
# API Routes
# =============================================================================

# Health check
app.include_router(health.router, tags=["Health"])

# Authentication
app.include_router(
    auth.router,
    prefix="/api/v1",
    tags=["Authentication"]
)

# User Profile Management
app.include_router(
    users.router,
    prefix="/api/v1",
    tags=["User Profile"]
)

# Document ingestion
app.include_router(
    ingestion.router,
    prefix="/api/v1/ingestion",
    tags=["Ingestion"]
)

# Chat and Q&A
app.include_router(
    chat.router,
    prefix="/api/v1/chat",
    tags=["Chat"]
)

# Structured extraction
app.include_router(
    extraction.router,
    prefix="/api/v1/extraction",
    tags=["Extraction"]
)

# Eligibility checking
app.include_router(
    eligibility.router,
    prefix="/api/v1/eligibility",
    tags=["Eligibility"]
)

# Job Radar, Profile Matching, Backup Pathways & Comparison
app.include_router(
    jobs.router,
    prefix="/api/v1/jobs",
    tags=["Jobs"]
)

# Reports & Calendar Export
app.include_router(
    reports.router,
    prefix="/api/v1/reports",
    tags=["Reports"]
)

# Exam Prep Quiz
app.include_router(
    quiz.router,
    prefix="/api/v1/quiz",
    tags=["Quiz"]
)

# Admin - Job Notification Management
app.include_router(
    admin.router,
    prefix="/api/v1/admin",
    tags=["Admin"]
)


# =============================================================================
# Root Endpoint
# =============================================================================

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "BharatGov AI",
        "version": "1.0.0",
        "description": "Multilingual Government Recruitment Intelligence Platform",
        "features": [
            "Smart document intelligence (PDF extraction, OCR)",
            "Multilingual RAG chatbot (Marathi, Hindi, English)",
            "Intelligent eligibility checker",
            "LangGraph agent workflow",
            "Category and disability provisions"
        ],
        "docs": "/docs" if settings.development_mode else None,
        "status": "operational"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        log_level=settings.log_level.lower()
    )
