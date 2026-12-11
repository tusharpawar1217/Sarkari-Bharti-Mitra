"""
BharatGov AI - User Profile Routes

User profile management, document uploads, and saved jobs.
"""

import asyncio
import os
import re
from datetime import datetime, date
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Body, Depends, File, Form, HTTPException, Query, UploadFile, status
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import (
    get_db_session,
    Document,
    Extraction,
    SavedJob,
    User,
    UserDocument,
    UserProfile,
)
from app.core.auth import get_current_active_user
from app.core.document_processor.ocr_handler import OCRHandler
from app.core.document_processor.pdf_extractor import PDFExtractor
from app.core.eligibility import (
    AgeRule,
    CandidateProfile,
    Category,
    DocumentChecklists,
    EligibilityChecker,
    EligibilityRules,
    QualificationRule,
)
from app.core.eligibility.profile import DisabilityType, EducationLevel, Gender, Qualification
from app.core.extraction.llm_client import LLMClient
from app.models.auth_schemas import (
    UserProfileCreate,
    UserProfileResponse,
    UserWithProfileResponse,
    UserUpdateRequest,
    UserDocumentResponse,
    SavedJobCreate,
    SavedJobUpdate,
    SavedJobResponse,
)

router = APIRouter(prefix="/users", tags=["User Profile"])

# Allowed document types and file extensions
ALLOWED_DOCUMENT_TYPES = {
    "aadhar": [".pdf", ".jpg", ".jpeg", ".png"],
    "pan": [".pdf", ".jpg", ".jpeg", ".png"],
    "photo": [".jpg", ".jpeg", ".png"],
    "degree": [".pdf", ".jpg", ".jpeg", ".png"],
    "certificate": [".pdf", ".jpg", ".jpeg", ".png"],
    "caste_certificate": [".pdf", ".jpg", ".jpeg", ".png"],
    "income_certificate": [".pdf", ".jpg", ".jpeg", ".png"],
    "domicile_certificate": [".pdf", ".jpg", ".jpeg", ".png"],
    "disability_certificate": [".pdf", ".jpg", ".jpeg", ".png"],
    "experience_certificate": [".pdf", ".jpg", ".jpeg", ".png"],
    "other": [".pdf", ".jpg", ".jpeg", ".png"],
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

_INDIAN_STATES = [
    "Maharashtra", "Karnataka", "Tamil Nadu", "Uttar Pradesh", "Madhya Pradesh",
    "Gujarat", "Rajasthan", "Bihar", "West Bengal", "Andhra Pradesh", "Telangana",
    "Kerala", "Punjab", "Haryana", "Odisha", "Assam", "Jharkhand", "Chhattisgarh",
    "Uttarakhand", "Himachal Pradesh", "Goa", "Delhi", "Jammu and Kashmir",
]


# =============================================================================
# User Profile Endpoints
# =============================================================================

@router.get("/me/profile", response_model=UserWithProfileResponse)
async def get_my_profile(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session)
) -> Any:
    """
    Get current user's profile with all details.
    
    Returns user information along with profile data if it exists.
    """
    # Fetch user with profile
    result = await db.execute(
        select(User)
        .options(selectinload(User.profile))
        .where(User.id == current_user.id)
    )
    user = result.scalar_one()
    
    return user


@router.post("/me/profile", response_model=UserProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_or_update_profile(
    profile_data: UserProfileCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session)
) -> Any:
    """
    Create or update user profile with personal details.
    
    This endpoint allows users to save their:
    - Personal information (DOB, gender, category)
    - Educational qualifications
    - Work experience
    - Disability/Ex-serviceman status
    - Location preferences
    - Identity documents (Aadhar, PAN)
    
    If profile exists, it will be updated. Otherwise, a new profile is created.
    """
    # Check if profile already exists
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == current_user.id)
    )
    existing_profile = result.scalar_one_or_none()
    
    if existing_profile:
        # Update existing profile
        for field, value in profile_data.model_dump(exclude_unset=True).items():
            setattr(existing_profile, field, value)
        
        await db.commit()
        await db.refresh(existing_profile)
        return existing_profile
    else:
        # Create new profile
        new_profile = UserProfile(
            user_id=current_user.id,
            **profile_data.model_dump(exclude_unset=True)
        )
        db.add(new_profile)
        await db.commit()
        await db.refresh(new_profile)
        return new_profile


@router.patch("/me", response_model=UserWithProfileResponse)
async def update_user_info(
    user_data: UserUpdateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session)
) -> Any:
    """
    Update user's basic information (name, phone).
    
    - **full_name**: Updated full name
    - **phone_number**: Updated phone number
    """
    # Update user fields
    for field, value in user_data.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    
    await db.commit()
    await db.refresh(current_user)
    
    # Fetch with profile
    result = await db.execute(
        select(User)
        .options(selectinload(User.profile))
        .where(User.id == current_user.id)
    )
    user = result.scalar_one()
    
    return user


# =============================================================================
# Document Management Endpoints
# =============================================================================

@router.post("/me/documents", response_model=UserDocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    document_type_q: Optional[str] = Query(None, alias="document_type"),
    document_type_f: Optional[str] = Form(None, alias="document_type"),
    auto_extract: bool = Query(True),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session)
) -> Any:
    """
    Upload a private user document (certificate, ID proof, etc.) and auto-fetch details.
    """
    document_type = document_type_f or document_type_q or ""
    # Validate document type
    if document_type not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid document type. Allowed: {', '.join(ALLOWED_DOCUMENT_TYPES.keys())}"
        )
    
    # Validate file extension
    file_ext = os.path.splitext(file.filename or "")[1].lower()
    if file_ext not in ALLOWED_DOCUMENT_TYPES[document_type]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type for {document_type}. Allowed: {', '.join(ALLOWED_DOCUMENT_TYPES[document_type])}"
        )
    
    # Read file content
    file_content = await file.read()
    file_size = len(file_content)
    
    # Validate file size
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE / (1024*1024)} MB"
        )
    
    # Create private upload directory scoped to user ID
    upload_dir = f"data/user_documents/{current_user.id}"
    os.makedirs(upload_dir, exist_ok=True)
    
    safe_name = os.path.basename(file.filename or f"document{file_ext}")
    file_path = os.path.join(upload_dir, f"{document_type}_{safe_name}")
    with open(file_path, "wb") as f:
        f.write(file_content)
    
    extracted_fields: Dict[str, Any] = {}
    is_verified = False
    verified_at = None

    if auto_extract and document_type != "photo":
        try:
            extracted_fields = await asyncio.to_thread(
                _extract_personal_doc_details, file_path, document_type
            )
            if extracted_fields.get("extracted_fields"):
                is_verified = True
                verified_at = datetime.utcnow()
        except Exception as e:
            logger.warning(f"Auto-extraction skipped for {safe_name}: {e}")

    # Create document record
    new_document = UserDocument(
        user_id=current_user.id,
        document_type=document_type,
        document_name=safe_name,
        file_path=file_path,
        file_size_bytes=file_size,
        mime_type=file.content_type or "application/octet-stream",
        is_verified=is_verified,
        verified_at=verified_at,
        extracted_data=extracted_fields or None,
    )
    
    db.add(new_document)
    if extracted_fields.get("extracted_fields"):
        await _merge_extracted_into_profile(
            db, current_user.id, extracted_fields["extracted_fields"]
        )
    await db.commit()
    await db.refresh(new_document)
    
    return new_document


@router.get("/me/documents", response_model=List[UserDocumentResponse])
async def get_my_documents(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session)
) -> Any:
    """
    Get all documents uploaded by current user.
    
    Returns list of all documents with metadata (excluding file content).
    """
    result = await db.execute(
        select(UserDocument)
        .where(UserDocument.user_id == current_user.id)
        .order_by(UserDocument.uploaded_at.desc())
    )
    documents = result.scalars().all()
    
    return documents


@router.delete("/me/documents/{document_id}")
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session)
) -> dict:
    """
    Delete a user document.
    
    - **document_id**: ID of the document to delete
    
    This will permanently delete both the database record and the file.
    """
    # Find document
    result = await db.execute(
        select(UserDocument)
        .where(
            UserDocument.id == document_id,
            UserDocument.user_id == current_user.id
        )
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Delete file from disk
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    # Delete database record
    await db.delete(document)
    await db.commit()
    
    return {"message": "Document deleted successfully"}


# =============================================================================
# Saved Jobs Endpoints
# =============================================================================

@router.post("/me/saved-jobs", response_model=SavedJobResponse, status_code=status.HTTP_201_CREATED)
async def save_job(
    job_data: SavedJobCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session)
) -> Any:
    """
    Save/bookmark a job for later.
    
    - **document_id**: ID of the job document from the vector database
    - **notes**: Optional personal notes about this job
    """
    # Check if already saved
    result = await db.execute(
        select(SavedJob)
        .where(
            SavedJob.user_id == current_user.id,
            SavedJob.document_id == job_data.document_id
        )
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job already saved"
        )
    
    # Create saved job
    new_saved_job = SavedJob(
        user_id=current_user.id,
        document_id=job_data.document_id,
        notes=job_data.notes,
        is_applied=False
    )
    
    db.add(new_saved_job)
    await db.commit()
    await db.refresh(new_saved_job)
    
    return new_saved_job


@router.get("/me/saved-jobs", response_model=List[SavedJobResponse])
async def get_saved_jobs(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session)
) -> Any:
    """
    Get all jobs saved by current user.
    
    Returns list of saved jobs with application status and eligibility data.
    """
    result = await db.execute(
        select(SavedJob)
        .where(SavedJob.user_id == current_user.id)
        .order_by(SavedJob.saved_at.desc())
    )
    saved_jobs = result.scalars().all()
    
    return saved_jobs


@router.patch("/me/saved-jobs/{job_id}", response_model=SavedJobResponse)
async def update_saved_job(
    job_id: int,
    job_update: SavedJobUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session)
) -> Any:
    """
    Update saved job details.
    
    - **job_id**: ID of the saved job
    - **is_applied**: Mark as applied
    - **application_date**: Date of application
    - **application_number**: Application reference number
    - **eligibility_status**: Result of eligibility check
    - **notes**: Personal notes
    """
    # Find saved job
    result = await db.execute(
        select(SavedJob)
        .where(
            SavedJob.id == job_id,
            SavedJob.user_id == current_user.id
        )
    )
    saved_job = result.scalar_one_or_none()
    
    if not saved_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved job not found"
        )
    
    # Update fields
    for field, value in job_update.model_dump(exclude_unset=True).items():
        setattr(saved_job, field, value)
    
    await db.commit()
    await db.refresh(saved_job)
    
    return saved_job


@router.delete("/me/saved-jobs/{job_id}")
async def delete_saved_job(
    job_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session)
) -> dict:
    """
    Remove a saved job from your list.
    
    - **job_id**: ID of the saved job to delete
    """
    # Find saved job
    result = await db.execute(
        select(SavedJob)
        .where(
            SavedJob.id == job_id,
            SavedJob.user_id == current_user.id
        )
    )
    saved_job = result.scalar_one_or_none()
    
    if not saved_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved job not found"
        )
    
    await db.delete(saved_job)
    await db.commit()
    
    return {"message": "Saved job deleted successfully"}


# =============================================================================
# Direct Document Detail Extraction & Private Job Validation
# =============================================================================

def _read_personal_doc_text(file_path: str) -> str:
    """Extract readable text from an uploaded personal PDF or image via OCR."""
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        extractor = PDFExtractor()
        pages, _ = extractor.extract_pdf(file_path)
        texts = [p.text.strip() for p in pages if p.text and p.text.strip()]
        if texts:
            return "\n".join(texts)
        # Fallback to OCR for scanned personal PDFs
        ocr = OCRHandler()
        ocr_texts = []
        for idx in range(min(len(pages), 3)):
            img = extractor.extract_page_as_image(file_path, idx, dpi=200)
            res = ocr.process_image(img, idx + 1)
            if res.text.strip():
                ocr_texts.append(res.text.strip())
        return "\n".join(ocr_texts)

    from PIL import Image
    ocr = OCRHandler()
    with Image.open(file_path) as img:
        res = ocr.process_image(img, 1)
        return res.text.strip()


def _parse_fields_regex(text: str, document_type: str) -> Dict[str, Any]:
    """Deterministically extract standard Indian identity/education/category fields."""
    fields: Dict[str, Any] = {}
    if not text:
        return fields

    # PAN number
    pan_match = re.search(r"\b([A-Z]{5}[0-9]{4}[A-Z])\b", text.upper())
    if pan_match:
        fields["pan_number"] = pan_match.group(1)

    # Aadhaar number (12 digits grouped or ungrouped)
    aadhaar_match = re.search(r"\b(\d{4}[\s-]?\d{4}[\s-]?\d{4})\b", text)
    if aadhaar_match:
        digits = re.sub(r"\D", "", aadhaar_match.group(1))
        if len(digits) == 12:
            fields["aadhar_number"] = digits

    # Date of birth (DD/MM/YYYY or DD-MM-YYYY or YYYY-MM-DD)
    dob_match = re.search(
        r"(?:DOB|Date\s*of\s*Birth|Birth\s*Date|जन्म\s*तिथि|जन्मतारीख)[:\s-]*(\d{2}[/-]\d{2}[/-]\d{4}|\d{4}-\d{2}-\d{2})",
        text,
        re.IGNORECASE,
    )
    if not dob_match:
        dob_match = re.search(r"\b(\d{2}[/-]\d{2}[/-](?:19|20)\d{2})\b", text)
    if dob_match:
        raw_dob = dob_match.group(1).replace("/", "-")
        for fmt in ("%d-%m-%Y", "%Y-%m-%d"):
            try:
                parsed = datetime.strptime(raw_dob, fmt).date()
                if 1950 <= parsed.year <= date.today().year - 14:
                    fields["date_of_birth"] = parsed.isoformat()
                break
            except ValueError:
                continue

    # Gender
    low = text.lower()
    if re.search(r"\bfemale\b|\bमहिला\b|\bस्त्री\b", low):
        fields["gender"] = "female"
    elif re.search(r"\bmale\b|\bपुरुष\b", low):
        fields["gender"] = "male"

    # Reservation category
    if document_type == "caste_certificate" or "caste" in low or "जाति" in low or "जात" in low:
        if re.search(r"\bscheduled\s*tribe\b|\bst\b", low):
            fields["category"] = "st"
        elif re.search(r"\bscheduled\s*caste\b|\bsc\b", low):
            fields["category"] = "sc"
        elif re.search(r"\bobc\b|\bother\s*backward\b|\bnon[-\s]*creamy\b", low):
            fields["category"] = "obc"
    elif document_type == "income_certificate" or re.search(r"\bews\b|\beconomically\s+weaker\b", low):
        if "ews" in low or "economically weaker" in low:
            fields["category"] = "ews"

    # Education / degree / percentage / year
    if document_type in ("degree", "certificate"):
        if re.search(r"\bph\.?d\b|\bdoctorate\b", low):
            fields["highest_qualification"] = "doctorate"
        elif re.search(r"\bm\.?tech\b|\bm\.?sc\b|\bm\.?a\b|\bm\.?com\b|\bmba\b|\bmca\b|\bmaster", low):
            fields["highest_qualification"] = "masters"
        elif re.search(r"\bb\.?e\.?\b|\bb\.?tech\b|\bb\.?sc\b|\bb\.?a\.?\b|\bb\.?com\b|\bbachelor|\bgraduate", low):
            fields["highest_qualification"] = "bachelors"
        elif "diploma" in low:
            fields["highest_qualification"] = "diploma"
        elif re.search(r"\b12th\b|\bhsc\b|\bhigher\s+secondary\b|\bintermediate\b", low):
            fields["highest_qualification"] = "intermediate"
        elif re.search(r"\b10th\b|\bssc\b|\bmatriculation\b", low):
            fields["highest_qualification"] = "high_school"

        pct_match = re.search(r"(\d{2}(?:\.\d{1,2})?)\s*%", text)
        if pct_match:
            pct = float(pct_match.group(1))
            if 20.0 <= pct <= 100.0:
                fields["percentage"] = pct

        yr_match = re.findall(r"\b((?:19|20)\d{2})\b", text)
        if yr_match:
            latest_yr = max(int(y) for y in yr_match if 1980 <= int(y) <= 2030)
            fields["passing_year"] = latest_yr

    # Disability certificate
    if document_type == "disability_certificate" or "disability" in low or "divyang" in low:
        dis_pct = re.search(r"(\d{2,3}(?:\.\d{1,2})?)\s*%", text)
        if dis_pct:
            pct_val = float(dis_pct.group(1))
            if 1.0 <= pct_val <= 100.0:
                fields["is_pwd"] = True
                fields["disability_percentage"] = pct_val

    # State detection
    for st in _INDIAN_STATES:
        if st.lower() in low:
            fields["state"] = st
            break

    return fields


def _extract_personal_doc_details(file_path: str, document_type: str) -> Dict[str, Any]:
    """Extract text and structured user profile fields from a personal vault document."""
    raw_text = _read_personal_doc_text(file_path)
    fields = _parse_fields_regex(raw_text, document_type)

    # Optional LLM refinement when substantial text was extracted
    if len(raw_text) >= 40:
        try:
            llm = LLMClient()
            prompt = (
                "Extract candidate profile details from this personal Indian official document text. "
                "Return ONLY JSON with nullable keys: "
                '{"date_of_birth": "YYYY-MM-DD or null", "gender": "male|female|other or null", '
                '"category": "general|sc|st|obc|ews or null", "highest_qualification": "high_school|intermediate|diploma|bachelors|masters|doctorate or null", '
                '"degree_name": "string or null", "specialization": "string or null", "percentage": null, '
                '"passing_year": null, "university": "string or null", "state": "string or null", '
                '"aadhar_number": "12 digits or null", "pan_number": "10 char PAN or null"}.\n\n'
                f"Document type: {document_type}\nText:\n{raw_text[:3500]}"
            )
            llm_data = llm.extract_json(prompt=prompt, temperature=0.0, max_retries=1) or {}
            for k, v in llm_data.items():
                if v is not None and str(v).strip() and k not in fields:
                    fields[k] = v
        except Exception as e:
            logger.debug(f"LLM refinement skipped for personal doc: {e}")

    return {
        "document_type": document_type,
        "text_preview": raw_text[:400],
        "char_count": len(raw_text),
        "extracted_fields": fields,
    }


async def _merge_extracted_into_profile(
    db: AsyncSession,
    user_id: int,
    extracted_fields: Dict[str, Any],
) -> UserProfile:
    """Safely merge extracted document fields into the user's private UserProfile."""
    res = await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    profile = res.scalar_one_or_none()
    if not profile:
        profile = UserProfile(user_id=user_id)
        db.add(profile)

    allowed_cols = {
        "date_of_birth", "gender", "category", "highest_qualification",
        "degree_name", "specialization", "percentage", "passing_year",
        "university", "state", "aadhar_number", "pan_number",
        "is_pwd", "disability_percentage",
    }
    for key, val in extracted_fields.items():
        if key not in allowed_cols or val is None:
            continue
        if key == "aadhar_number" and not re.fullmatch(r"\d{12}", str(val)):
            continue
        if key == "pan_number" and not re.fullmatch(r"[A-Z]{5}[0-9]{4}[A-Z]", str(val).upper()):
            continue
        if getattr(profile, key, None) in (None, "", False):
            setattr(profile, key, val)

    return profile


@router.post("/me/documents/{document_id}/extract")
async def extract_personal_document(
    document_id: int,
    auto_fill_profile: bool = Query(True),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Fetch personal details from a private vault document and optionally auto-fill profile."""
    res = await db.execute(
        select(UserDocument).where(
            UserDocument.id == document_id,
            UserDocument.user_id == current_user.id,
        )
    )
    doc = res.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if not os.path.exists(doc.file_path):
        raise HTTPException(status_code=404, detail="Stored document file not found")

    result = await asyncio.to_thread(
        _extract_personal_doc_details, doc.file_path, doc.document_type
    )
    doc.extracted_data = result
    if result.get("extracted_fields"):
        doc.is_verified = True
        doc.verified_at = datetime.utcnow()
        if auto_fill_profile:
            await _merge_extracted_into_profile(
                db, current_user.id, result["extracted_fields"]
            )
    await db.commit()
    await db.refresh(doc)

    return {
        "success": True,
        "document_id": doc.id,
        "is_verified": doc.is_verified,
        "extracted_data": result,
    }


def _to_education_level(raw: Optional[str]) -> EducationLevel:
    low = (raw or "").lower()
    if low in ("doctorate", "phd"):
        return EducationLevel.DOCTORATE
    if low in ("masters", "post_graduate", "pg"):
        return EducationLevel.MASTERS
    if low in ("bachelors", "graduate", "degree"):
        return EducationLevel.BACHELORS
    if low == "diploma":
        return EducationLevel.DIPLOMA
    if low in ("intermediate", "12th", "hsc"):
        return EducationLevel.INTERMEDIATE
    return EducationLevel.HIGH_SCHOOL


def _build_candidate_profile_from_db(user: User, prof: UserProfile) -> CandidateProfile:
    """Convert private User + UserProfile DB records into EligibilityChecker's CandidateProfile."""
    if not prof.date_of_birth:
        raise HTTPException(
            status_code=400,
            detail="Please add your Date of Birth (or upload an ID/Marksheet to auto-fetch it) before validating a job.",
        )
    dob = datetime.strptime(prof.date_of_birth, "%Y-%m-%d").date()
    gender = Gender(prof.gender) if prof.gender in ("male", "female", "other") else Gender.MALE
    category = Category(prof.category) if prof.category in ("general", "sc", "st", "obc", "ews") else Category.GENERAL
    edu_level = _to_education_level(prof.highest_qualification)

    is_pwd = bool(prof.is_pwd)
    dis_type = DisabilityType.LOCOMOTOR if is_pwd else DisabilityType.NONE
    dis_pct = prof.disability_percentage if is_pwd else None
    if is_pwd and dis_pct is None:
        dis_pct = 40.0

    return CandidateProfile(
        name=user.full_name,
        date_of_birth=dob,
        gender=gender,
        category=category,
        is_pwd=is_pwd,
        disability_type=dis_type,
        disability_percentage=dis_pct,
        is_ex_serviceman=bool(prof.is_ex_serviceman),
        domicile_state=prof.state,
        qualifications=[
            Qualification(
                level=edu_level,
                field=prof.specialization or prof.degree_name or "General",
                percentage=prof.percentage,
            )
        ],
        work_experience_years=float(prof.total_experience_years or 0.0),
    )


_VAULT_DOC_MAPPING = {
    "Photo ID": {"aadhar", "pan"},
    "Educational Qualification": {"degree", "certificate"},
    "Caste Certificate": {"caste_certificate"},
    "Non-Creamy Layer": {"income_certificate", "caste_certificate"},
    "EWS": {"income_certificate"},
    "Disability": {"disability_certificate"},
    "Ex-Serviceman": {"experience_certificate", "certificate"},
    "Domicile": {"domicile_certificate", "aadhar"},
    "Photograph": {"photo"},
}


@router.post("/me/validate-job")
async def validate_job_with_private_vault(
    payload: Dict[str, Any] = Body(...),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Validate a job notification or uploaded PDF exclusively against the logged-in
    user's private profile and private document vault.
    """
    prof_res = await db.execute(
        select(UserProfile).where(UserProfile.user_id == current_user.id)
    )
    prof = prof_res.scalar_one_or_none()
    if not prof:
        raise HTTPException(
            status_code=400,
            detail="Your private profile is empty. Save your details or upload a document first.",
        )

    candidate = _build_candidate_profile_from_db(current_user, prof)

    docs_res = await db.execute(
        select(UserDocument).where(UserDocument.user_id == current_user.id)
    )
    vault_docs = docs_res.scalars().all()
    vault_by_type: Dict[str, List[UserDocument]] = {}
    for d in vault_docs:
        vault_by_type.setdefault(d.document_type, []).append(d)

    # Resolve target job rules
    notification_id = payload.get("notification_id")
    document_id = payload.get("document_id")

    target_title = payload.get("job_title") or "Selected Government Job"
    required_state = "All India"
    rules: Optional[EligibilityRules] = None

    if notification_id:
        from app.api.routes.jobs import get_notification_detail

        item = await get_notification_detail(notification_id, db=db)
        target_title = item["title"]
        required_state = item.get("state") or "All India"
        rules = EligibilityRules(
            job_title=target_title,
            job_code=item.get("advt_no"),
            age_rule=AgeRule(
                min_age=max(18, int(item.get("min_age") or 18)),
                max_age=min(100, int(item.get("max_age") or 35)),
                relaxations=AgeRule.get_standard_relaxations(),
            ),
            qualification_rule=QualificationRule(
                required_level=_to_education_level(item.get("qualification_level")),
                required_fields=[],
                allow_higher=True,
            ),
        )
    elif document_id:
        from app.api.routes.eligibility import _build_rules_from_extraction

        ext_res = await db.execute(
            select(Extraction)
            .where(Extraction.document_id == document_id)
            .order_by(Extraction.id.desc())
        )
        ext = ext_res.scalar_one_or_none()
        if not ext:
            raise HTTPException(status_code=404, detail="Extracted data not found for document")
        rules = _build_rules_from_extraction(ext.extraction_data)
        target_title = rules.job_title
    else:
        rules = EligibilityRules(
            job_title=target_title,
            age_rule=AgeRule(
                min_age=int(payload.get("min_age", 18)),
                max_age=int(payload.get("max_age", 32)),
                relaxations=AgeRule.get_standard_relaxations(),
            ),
            qualification_rule=QualificationRule(
                required_level=_to_education_level(payload.get("required_level")),
                required_fields=[],
                allow_higher=True,
            ),
        )

    checker = EligibilityChecker()
    elig_result = checker.check_eligibility(candidate, rules)
    state_match = (
        required_state == "All India"
        or not prof.state
        or prof.state.strip().lower() == required_state.strip().lower()
    )
    overall_eligible = elig_result.eligible and state_match

    # Validate private document vault readiness against official checklist
    checklist = DocumentChecklists.get_checklist_for_category(
        category=Category(candidate.category),
        is_pwd=candidate.is_pwd,
        is_ex_serviceman=candidate.is_ex_serviceman,
    )
    docs_present = []
    docs_missing = []
    for req_doc in checklist:
        matched_types = set()
        for prefix, doc_types in _VAULT_DOC_MAPPING.items():
            if prefix.lower() in req_doc.name.lower():
                matched_types |= doc_types
        found_docs = []
        for t in matched_types:
            found_docs.extend(vault_by_type.get(t, []))

        if found_docs:
            docs_present.append({
                "required_name": req_doc.name,
                "mandatory": req_doc.mandatory,
                "uploaded_file": found_docs[0].document_name,
                "document_type": found_docs[0].document_type,
                "verified": found_docs[0].is_verified,
            })
        else:
            docs_missing.append({
                "required_name": req_doc.name,
                "description": req_doc.description,
                "mandatory": req_doc.mandatory,
                "suggested_types": sorted(matched_types),
            })

    total_docs = len(checklist) or 1
    doc_readiness_pct = int(round((len(docs_present) / total_docs) * 100))

    return {
        "success": True,
        "private_user": current_user.email,
        "job_title": target_title,
        "eligible": overall_eligible,
        "eligibility_confidence": elig_result.confidence,
        "doc_readiness_pct": doc_readiness_pct,
        "rules_checked": elig_result.rules_checked,
        "missing_requirements": elig_result.missing_requirements + ([] if state_match else [f"Requires {required_state} domicile"]),
        "recommendations": elig_result.recommendations,
        "documents_present": docs_present,
        "documents_missing": docs_missing,
        "profile_snapshot": {
            "full_name": current_user.full_name,
            "date_of_birth": prof.date_of_birth,
            "category": prof.category,
            "highest_qualification": prof.highest_qualification,
            "state": prof.state,
            "aadhar_masked": f"XXXX-XXXX-{prof.aadhar_number[-4:]}" if prof.aadhar_number else None,
            "pan_number": prof.pan_number,
        },
    }
