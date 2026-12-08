"""
BharatGov AI - Pydantic Schemas

Data models for API requests, responses, and structured extraction.
"""

from datetime import date, datetime
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, HttpUrl, field_validator


# =============================================================================
# Enums
# =============================================================================

class LanguageEnum(str, Enum):
    """Supported languages."""
    ENGLISH = "en"
    HINDI = "hi"
    MARATHI = "mr"


class CategoryEnum(str, Enum):
    """Reservation categories."""
    GENERAL = "GENERAL"
    SC = "SC"
    ST = "ST"
    OBC = "OBC"
    OBC_NCL = "OBC_NCL"
    EWS = "EWS"


class DisabilityTypeEnum(str, Enum):
    """Types of disabilities (PwBD)."""
    BLINDNESS = "BLINDNESS"
    LOW_VISION = "LOW_VISION"
    HEARING_IMPAIRED = "HEARING_IMPAIRED"
    LOCOMOTOR = "LOCOMOTOR"
    CEREBRAL_PALSY = "CEREBRAL_PALSY"
    INTELLECTUAL = "INTELLECTUAL"
    MULTIPLE = "MULTIPLE"
    OTHER = "OTHER"


class EligibilityStatusEnum(str, Enum):
    """Eligibility determination status."""
    ELIGIBLE = "ELIGIBLE"
    NOT_ELIGIBLE = "NOT_ELIGIBLE"
    NEEDS_VERIFICATION = "NEEDS_VERIFICATION"


class DocumentTypeEnum(str, Enum):
    """Required document types."""
    CASTE_CERTIFICATE = "CASTE_CERTIFICATE"
    NCL_CERTIFICATE = "NCL_CERTIFICATE"
    EWS_CERTIFICATE = "EWS_CERTIFICATE"
    DISABILITY_CERTIFICATE = "DISABILITY_CERTIFICATE"
    DOMICILE_CERTIFICATE = "DOMICILE_CERTIFICATE"
    DEGREE_CERTIFICATE = "DEGREE_CERTIFICATE"
    EXPERIENCE_CERTIFICATE = "EXPERIENCE_CERTIFICATE"
    PHOTO_ID = "PHOTO_ID"
    OTHER = "OTHER"


# =============================================================================
# Document Ingestion Schemas
# =============================================================================

class DocumentUploadRequest(BaseModel):
    """Request schema for document upload."""
    source_type: str = Field(..., description="Source type: pdf_upload or url")
    source_url: Optional[HttpUrl] = Field(None, description="URL for web scraping")
    language_hint: Optional[LanguageEnum] = Field(None, description="Expected document language")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")


class DocumentUploadResponse(BaseModel):
    """Response schema for document upload."""
    document_id: str = Field(..., description="Unique document identifier")
    filename: str = Field(..., description="Uploaded filename")
    file_size_bytes: int = Field(..., description="File size in bytes")
    detected_language: LanguageEnum = Field(..., description="Detected language")
    page_count: int = Field(..., description="Number of pages")
    has_scanned_pages: bool = Field(..., description="Whether OCR was required")
    processing_time_seconds: float = Field(..., description="Processing time")
    message: str = Field(..., description="Status message")


# =============================================================================
# Structured Extraction Schemas
# =============================================================================

class VacancyBreakdown(BaseModel):
    """Vacancy breakdown by category."""
    total: int = Field(..., description="Total vacancies")
    general: Optional[int] = Field(None, description="General category vacancies")
    sc: Optional[int] = Field(None, description="SC vacancies")
    st: Optional[int] = Field(None, description="ST vacancies")
    obc: Optional[int] = Field(None, description="OBC vacancies")
    ews: Optional[int] = Field(None, description="EWS vacancies")
    pwbd: Optional[int] = Field(None, description="PwBD vacancies")
    ex_serviceman: Optional[int] = Field(None, description="Ex-serviceman vacancies")


class AgeLimit(BaseModel):
    """Age limit information."""
    minimum_age: Optional[int] = Field(None, description="Minimum age in years")
    maximum_age: Optional[int] = Field(None, description="Maximum age in years")
    cutoff_date: Optional[str] = Field(None, description="Age calculation cutoff date")
    relaxations: Dict[str, int] = Field(
        default_factory=dict,
        description="Category-wise age relaxations in years"
    )


class QualificationRequirement(BaseModel):
    """Educational qualification requirement."""
    degree_level: str = Field(..., description="Degree level (e.g., Bachelor's, Master's)")
    required_degrees: List[str] = Field(..., description="Required degree names")
    streams: Optional[List[str]] = Field(None, description="Required streams/specializations")
    minimum_percentage: Optional[float] = Field(None, description="Minimum percentage required")
    equivalent_degrees_accepted: bool = Field(default=True, description="Whether equivalents accepted")
    additional_requirements: Optional[str] = Field(None, description="Additional requirements")


class ImportantDate(BaseModel):
    """Important date with description."""
    event: str = Field(..., description="Event description")
    date: str = Field(..., description="Date (YYYY-MM-DD format)")
    time: Optional[str] = Field(None, description="Time if specified")


class SelectionProcess(BaseModel):
    """Selection process stages."""
    stages: List[str] = Field(..., description="List of selection stages")
    description: Optional[str] = Field(None, description="Detailed description")


class FeeStructure(BaseModel):
    """Application fee structure."""
    general: Optional[float] = Field(None, description="Fee for general category")
    obc: Optional[float] = Field(None, description="Fee for OBC")
    sc_st: Optional[float] = Field(None, description="Fee for SC/ST")
    ews: Optional[float] = Field(None, description="Fee for EWS")
    pwbd: Optional[float] = Field(None, description="Fee for PwBD")
    female: Optional[float] = Field(None, description="Fee for female candidates")
    exemptions: Optional[str] = Field(None, description="Fee exemption details")


class RecruitmentExtraction(BaseModel):
    """Complete structured extraction from recruitment notice."""
    document_id: str = Field(..., description="Document identifier")
    organization: Optional[str] = Field(None, description="Recruiting organization")
    advertisement_number: Optional[str] = Field(None, description="Advertisement/notification number")
    posts: List[str] = Field(..., description="List of post names")
    vacancies: VacancyBreakdown = Field(..., description="Vacancy breakdown")
    qualification: QualificationRequirement = Field(..., description="Qualification requirements")
    age_limit: AgeLimit = Field(..., description="Age limit and relaxations")
    fee: Optional[FeeStructure] = Field(None, description="Application fee structure")
    important_dates: List[ImportantDate] = Field(..., description="Important dates")
    selection_process: SelectionProcess = Field(..., description="Selection process")
    application_link: Optional[HttpUrl] = Field(None, description="Online application link")
    official_website: Optional[HttpUrl] = Field(None, description="Official website")
    extracted_at: datetime = Field(default_factory=datetime.utcnow, description="Extraction timestamp")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence")
    
    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "doc_12345",
                "organization": "Union Public Service Commission",
                "advertisement_number": "UPSC-2024-001",
                "posts": ["Technical Assistant", "Junior Engineer"],
                "vacancies": {
                    "total": 50,
                    "general": 20,
                    "sc": 10,
                    "st": 5,
                    "obc": 10,
                    "ews": 5
                },
                "qualification": {
                    "degree_level": "Bachelor's",
                    "required_degrees": ["B.E.", "B.Tech"],
                    "streams": ["Computer Science", "Information Technology"],
                    "minimum_percentage": 60.0
                },
                "age_limit": {
                    "minimum_age": 18,
                    "maximum_age": 30,
                    "cutoff_date": "2024-01-01",
                    "relaxations": {"SC": 5, "ST": 5, "OBC": 3}
                },
                "important_dates": [
                    {"event": "Application Start", "date": "2024-02-01"},
                    {"event": "Application End", "date": "2024-03-01"}
                ],
                "selection_process": {
                    "stages": ["Written Exam", "Interview"]
                },
                "confidence_score": 0.92
            }
        }


# =============================================================================
# Chat and Q&A Schemas
# =============================================================================

class ChatMessage(BaseModel):
    """Chat message."""
    role: str = Field(..., description="Message role: user or assistant")
    content: str = Field(..., description="Message content")
    language: Optional[LanguageEnum] = Field(None, description="Message language")


class Citation(BaseModel):
    """Source citation for an answer."""
    page_number: int = Field(..., description="PDF page number")
    section: Optional[str] = Field(None, description="Section name")
    quoted_text: str = Field(..., description="Exact quoted text from source")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Citation confidence")


class ChatRequest(BaseModel):
    """Request schema for chat."""
    document_id: str = Field(..., description="Document to query")
    question: str = Field(..., description="User question")
    language: LanguageEnum = Field(default=LanguageEnum.ENGLISH, description="Query language")
    conversation_history: List[ChatMessage] = Field(
        default_factory=list,
        description="Previous conversation messages"
    )


class ChatResponse(BaseModel):
    """Response schema for chat."""
    answer: str = Field(..., description="Generated answer")
    citations: List[Citation] = Field(..., description="Source citations")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Answer confidence")
    abstained: bool = Field(default=False, description="Whether system abstained due to low confidence")
    detected_language: LanguageEnum = Field(..., description="Detected question language")
    answer_language: LanguageEnum = Field(..., description="Answer language")
    processing_time_seconds: float = Field(..., description="Processing time")


# =============================================================================
# Eligibility Checker Schemas
# =============================================================================

class CandidateProfile(BaseModel):
    """Candidate profile for eligibility checking."""
    date_of_birth: date = Field(..., description="Date of birth (YYYY-MM-DD)")
    category: CategoryEnum = Field(..., description="Reservation category")
    gender: Optional[str] = Field(None, description="Gender")
    nationality: str = Field(default="Indian", description="Nationality")
    domicile_state: Optional[str] = Field(None, description="Domicile state")
    
    # Qualification
    highest_qualification: str = Field(..., description="Highest qualification")
    degree_name: str = Field(..., description="Degree name")
    stream: Optional[str] = Field(None, description="Stream/specialization")
    graduation_year: int = Field(..., description="Year of graduation")
    percentage: Optional[float] = Field(None, ge=0.0, le=100.0, description="Percentage/CGPA")
    
    # Disability
    has_disability: bool = Field(default=False, description="Whether candidate has disability")
    disability_type: Optional[DisabilityTypeEnum] = Field(None, description="Type of disability")
    disability_percentage: Optional[float] = Field(None, ge=0.0, le=100.0, description="Disability percentage")
    
    # Ex-serviceman
    is_ex_serviceman: bool = Field(default=False, description="Ex-serviceman status")
    service_years: Optional[int] = Field(None, description="Years of service")
    
    # Experience
    has_experience: bool = Field(default=False, description="Whether candidate has experience")
    experience_years: Optional[float] = Field(None, description="Years of relevant experience")
    
    @field_validator("percentage")
    @classmethod
    def validate_percentage(cls, v: Optional[float]) -> Optional[float]:
        """Validate percentage is within range."""
        if v is not None and (v < 0 or v > 100):
            raise ValueError("Percentage must be between 0 and 100")
        return v


class EligibilityCriterion(BaseModel):
    """Individual eligibility criterion evaluation."""
    criterion_name: str = Field(..., description="Criterion name")
    status: EligibilityStatusEnum = Field(..., description="Evaluation status")
    details: str = Field(..., description="Detailed explanation")
    cited_clause: Optional[str] = Field(None, description="Cited notification clause")
    page_reference: Optional[int] = Field(None, description="Page number reference")


class EligibilityReport(BaseModel):
    """Complete eligibility evaluation report."""
    document_id: str = Field(..., description="Document identifier")
    candidate_profile: CandidateProfile = Field(..., description="Candidate profile")
    overall_status: EligibilityStatusEnum = Field(..., description="Overall eligibility status")
    criteria_evaluations: List[EligibilityCriterion] = Field(..., description="Individual criterion evaluations")
    required_documents: List[DocumentTypeEnum] = Field(..., description="Required documents")
    warnings: List[str] = Field(default_factory=list, description="Important warnings")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")
    generated_at: datetime = Field(default_factory=datetime.utcnow, description="Report generation time")
    
    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "doc_12345",
                "overall_status": "ELIGIBLE",
                "criteria_evaluations": [
                    {
                        "criterion_name": "Age Eligibility",
                        "status": "ELIGIBLE",
                        "details": "Candidate age is 27 years. Maximum age is 35 years (30 + 5 SC relaxation).",
                        "page_reference": 5
                    }
                ],
                "required_documents": ["CASTE_CERTIFICATE", "DEGREE_CERTIFICATE"],
                "warnings": ["Please verify caste certificate validity"],
                "recommendations": ["Apply before the deadline"]
            }
        }


# =============================================================================
# Document Comparison Schemas
# =============================================================================

class ComparisonRequest(BaseModel):
    """Request to compare two recruitment notices."""
    document_id_1: str = Field(..., description="First document ID")
    document_id_2: str = Field(..., description="Second document ID")
    comparison_aspects: List[str] = Field(
        default=["vacancies", "qualification", "age_limit", "fee", "selection_process"],
        description="Aspects to compare"
    )


class ComparisonResponse(BaseModel):
    """Side-by-side comparison of two notices."""
    document_1: RecruitmentExtraction = Field(..., description="First document extraction")
    document_2: RecruitmentExtraction = Field(..., description="Second document extraction")
    differences: Dict[str, Any] = Field(..., description="Key differences")
    recommendations: str = Field(..., description="Which is better for user profile")


# =============================================================================
# Calendar Export Schemas
# =============================================================================

class CalendarExportRequest(BaseModel):
    """Request to export important dates to calendar."""
    document_id: str = Field(..., description="Document ID")
    event_types: List[str] = Field(
        default=["application_deadline", "exam_date", "result_date"],
        description="Event types to include"
    )


class CalendarExportResponse(BaseModel):
    """Calendar file (.ics) response."""
    ics_content: str = Field(..., description="iCalendar format content")
    events_count: int = Field(..., description="Number of events")
    filename: str = Field(..., description="Suggested filename")


# =============================================================================
# Health and Status Schemas
# =============================================================================

class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Application status")
    version: str = Field(..., description="Application version")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    database_connected: bool = Field(..., description="Database connection status")
    vector_db_initialized: bool = Field(..., description="Vector DB status")
    llm_provider: str = Field(..., description="Current LLM provider")
