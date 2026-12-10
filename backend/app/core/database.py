"""
BharatGov AI - Database Configuration

SQLAlchemy async setup for PostgreSQL.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import Column, String, Integer, Float, DateTime, Boolean, JSON, Text, ForeignKey
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func
from loguru import logger

from app.config import settings


# Create async engine
# Convert postgresql:// to postgresql+asyncpg://
database_url = settings.database_url
if database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)

# Configure engine based on database type
if database_url.startswith("sqlite"):
    engine = create_async_engine(
        database_url,
        echo=settings.debug,
        connect_args={"check_same_thread": False}
    )
else:
    engine = create_async_engine(
        database_url,
        echo=settings.debug,
        pool_size=settings.database_pool_size,
        max_overflow=settings.database_max_overflow,
    )

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Base class for models
Base = declarative_base()


# =============================================================================
# Database Models
# =============================================================================

class Document(Base):
    """Document metadata table."""
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    source_type = Column(String, nullable=False)  # pdf_upload, url
    source_url = Column(String, nullable=True)
    file_path = Column(String, nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    page_count = Column(Integer, nullable=False)
    detected_language = Column(String, nullable=False)
    has_scanned_pages = Column(Boolean, default=False)
    processing_time_seconds = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    extractions = relationship("Extraction", back_populates="document", cascade="all, delete-orphan")
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")
    queries = relationship("Query", back_populates="document", cascade="all, delete-orphan")


class Extraction(Base):
    """Structured extraction results table."""
    __tablename__ = "extractions"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    document_id = Column(String, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    extraction_data = Column(JSON, nullable=False)  # Complete RecruitmentExtraction as JSON
    confidence_score = Column(Float, nullable=False)
    extracted_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="extractions")


class DocumentChunk(Base):
    """Document chunks for retrieval table."""
    __tablename__ = "document_chunks"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    document_id = Column(String, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    page_number = Column(Integer, nullable=True)
    section_name = Column(String, nullable=True)
    chunk_metadata = Column(JSON, nullable=True)  # Renamed from 'metadata' to avoid SQLAlchemy conflict
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="chunks")


class Query(Base):
    """User queries and responses table."""
    __tablename__ = "queries"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    document_id = Column(String, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    question = Column(Text, nullable=False)
    question_language = Column(String, nullable=False)
    answer = Column(Text, nullable=False)
    answer_language = Column(String, nullable=False)
    citations = Column(JSON, nullable=False)  # List of citations
    confidence_score = Column(Float, nullable=False)
    abstained = Column(Boolean, default=False)
    processing_time_seconds = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="queries")


class EligibilityCheck(Base):
    """Eligibility check results table."""
    __tablename__ = "eligibility_checks"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    document_id = Column(String, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    candidate_profile = Column(JSON, nullable=False)  # CandidateProfile as JSON
    overall_status = Column(String, nullable=False)  # ELIGIBLE, NOT_ELIGIBLE, NEEDS_VERIFICATION
    criteria_evaluations = Column(JSON, nullable=False)  # List of evaluations
    required_documents = Column(JSON, nullable=False)  # List of document types
    warnings = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())


class Feedback(Base):
    """User feedback table."""
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    query_id = Column(Integer, ForeignKey("queries.id", ondelete="CASCADE"), nullable=True)
    rating = Column(Integer, nullable=True)  # 1-5 stars
    feedback_type = Column(String, nullable=False)  # helpful, not_helpful, incorrect, other
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# =============================================================================
# Database Functions
# =============================================================================

async def init_db():
    """Initialize database tables."""
    try:
        async with engine.begin() as conn:
            # Create all tables
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.warning(f"⚠️  Database initialization skipped: {e}")
        logger.warning("Server will run without database persistence")


async def close_db():
    """Close database connections."""
    try:
        await engine.dispose()
        logger.info("✅ Database connections closed")
    except Exception as e:
        logger.warning(f"⚠️  Error closing database: {e}")


@asynccontextmanager
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Get database session.
    
    Usage:
        async with get_db() as db:
            # Use db session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency for FastAPI routes.
    
    Usage:
        @app.get("/endpoint")
        async def endpoint(db: AsyncSession = Depends(get_db_session)):
            # Use db
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
