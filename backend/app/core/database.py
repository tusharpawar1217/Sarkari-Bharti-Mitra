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


class User(Base):
    """User authentication table."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    documents = relationship("UserDocument", back_populates="user", cascade="all, delete-orphan")
    saved_jobs = relationship("SavedJob", back_populates="user", cascade="all, delete-orphan")


class UserProfile(Base):
    """User profile with personal details for eligibility checking."""
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Personal Information
    date_of_birth = Column(String, nullable=True)  # YYYY-MM-DD
    gender = Column(String, nullable=True)  # male, female, other
    category = Column(String, nullable=True)  # general, sc, st, obc, ews
    
    # Educational Qualifications
    highest_qualification = Column(String, nullable=True)  # 10th, 12th, graduate, post_graduate, etc.
    degree_name = Column(String, nullable=True)
    specialization = Column(String, nullable=True)
    percentage = Column(Float, nullable=True)
    passing_year = Column(Integer, nullable=True)
    university = Column(String, nullable=True)
    
    # Additional Qualifications
    additional_qualifications = Column(JSON, nullable=True)  # List of additional degrees/certifications
    
    # Experience
    total_experience_years = Column(Float, nullable=True)
    current_organization = Column(String, nullable=True)
    
    # Disability Information
    is_pwd = Column(Boolean, default=False)  # Person with Disability
    disability_type = Column(String, nullable=True)
    disability_percentage = Column(Float, nullable=True)
    
    # Ex-Serviceman
    is_ex_serviceman = Column(Boolean, default=False)
    service_years = Column(Float, nullable=True)
    
    # Location Preferences
    state = Column(String, nullable=True)
    city = Column(String, nullable=True)
    preferred_locations = Column(JSON, nullable=True)  # List of preferred work locations
    
    # Other Details
    aadhar_number = Column(String, nullable=True)
    pan_number = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="profile")


class UserDocument(Base):
    """User uploaded documents (certificates, ID proofs, etc.)."""
    __tablename__ = "user_documents"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    document_type = Column(String, nullable=False)  # aadhar, pan, photo, degree, certificate, caste_certificate, etc.
    document_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    mime_type = Column(String, nullable=False)
    
    # Verification status
    is_verified = Column(Boolean, default=False)
    verified_at = Column(DateTime(timezone=True), nullable=True)
    extracted_data = Column(JSON, nullable=True)
    
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="documents")


class JobNotification(Base):
    """Government job notifications table - managed by admins."""
    __tablename__ = "job_notifications"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    notification_id = Column(String, unique=True, index=True, nullable=False)  # e.g., "notif_ssc_cgl_2026"
    
    # Basic Information
    title = Column(String, nullable=False)
    organization = Column(String, nullable=False, index=True)
    advt_no = Column(String, nullable=False)
    board_type = Column(String, nullable=False, index=True)  # latest_jobs, admit_card, result, answer_key, upcoming
    sector = Column(String, nullable=False, index=True)  # Defence & CAPF, Railways, Banking, etc.
    state = Column(String, nullable=False, index=True)  # All India, Maharashtra, Delhi, etc.
    
    # Qualification Requirements
    qualification_level = Column(String, nullable=False)  # high_school, intermediate, bachelors, etc.
    qualification_label = Column(String, nullable=False)
    
    # Vacancy Details
    vacancies = Column(Integer, nullable=True)
    vacancy_breakdown = Column(JSON, nullable=False)  # {"UR": 100, "OBC": 50, "SC": 30, ...}
    
    # Age Criteria
    min_age = Column(Integer, nullable=False)
    max_age = Column(Integer, nullable=False)
    
    # Fee Structure
    fee = Column(JSON, nullable=False)  # {"general_obc_ews": 100, "sc_st_female": 0}
    pay_scale = Column(String, nullable=False)
    
    # Important Dates
    start_date = Column(String, nullable=False)  # ISO date string YYYY-MM-DD
    last_date = Column(String, nullable=False)  # ISO date string YYYY-MM-DD
    exam_date = Column(String, nullable=True)  # ISO date string YYYY-MM-DD or null
    
    # Selection Process
    selection_stages = Column(JSON, nullable=False)  # List of stages
    highlights = Column(JSON, nullable=False)  # List of key highlights
    
    # Links
    official_url = Column(String, nullable=False)
    
    # Flags
    is_new = Column(Boolean, default=False)
    is_expired = Column(Boolean, default=False, index=True)
    physical_required = Column(Boolean, default=False)
    is_uploaded = Column(Boolean, default=False)  # True if from PDF upload
    
    # Metadata
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


class SavedJob(Base):
    """User saved/bookmarked jobs."""
    __tablename__ = "saved_jobs"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    document_id = Column(String, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    
    # Application status
    is_applied = Column(Boolean, default=False)
    application_date = Column(DateTime(timezone=True), nullable=True)
    application_number = Column(String, nullable=True)
    
    # Eligibility check results
    eligibility_status = Column(String, nullable=True)  # eligible, not_eligible, needs_verification
    eligibility_data = Column(JSON, nullable=True)  # Stored eligibility check result
    
    notes = Column(Text, nullable=True)
    
    saved_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="saved_jobs")
    document = relationship("Document")


# =============================================================================
# Database Functions
# =============================================================================

async def init_db():
    """Initialize database tables."""
    try:
        from sqlalchemy import text
        async with engine.begin() as conn:
            # Create all tables
            await conn.run_sync(Base.metadata.create_all)
            # Safely migrate existing SQLite user_documents table if extracted_data column is missing
            if database_url.startswith("sqlite"):
                cols = await conn.execute(text("PRAGMA table_info(user_documents)"))
                col_names = {row[1] for row in cols.fetchall()}
                if "extracted_data" not in col_names:
                    await conn.execute(text("ALTER TABLE user_documents ADD COLUMN extracted_data JSON"))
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


async def save_page_chunks(
    db: AsyncSession,
    document_id: str,
    pages: list[dict],
) -> list[str]:
    """Persist non-empty extracted page texts into document_chunks and return them."""
    from sqlalchemy import insert

    chunk_rows = []
    texts: list[str] = []
    for idx, page in enumerate(pages):
        text = (page.get("text") or "").strip()
        if not text:
            continue
        texts.append(text)
        chunk_rows.append(
            {
                "document_id": document_id,
                "chunk_index": idx,
                "content": text,
                "page_number": page.get("page_number"),
                "section_name": None,
                "chunk_metadata": {
                    "confidence": page.get("confidence"),
                    "is_scanned": page.get("is_scanned"),
                },
            }
        )

    if chunk_rows:
        await db.execute(insert(DocumentChunk).values(chunk_rows))

    return texts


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
