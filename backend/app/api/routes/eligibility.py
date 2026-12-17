"""
BharatGov AI - Eligibility API Routes

Endpoints for candidate profile management and eligibility checking.
"""

from fastapi import APIRouter, HTTPException, Body, Depends
from typing import List, Dict, Any, Optional
from datetime import date, datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert
from loguru import logger

from app.core.database import get_db_session, Extraction, EligibilityCheck
from app.core.eligibility import (
    CandidateProfile,
    ProfileManager,
    EligibilityChecker,
    EligibilityRules,
    EligibilityResult,
    AgeRule,
    AgeRelaxation,
    QualificationRule,
    ExperienceRule,
    DomicileRule,
    CategoryRule,
    DisabilityRule,
    CategoryProvisions,
    DocumentChecklists,
    ReservationCalculator,
    Category,
    DisabilityType
)
from app.core.eligibility.profile import EducationLevel

router = APIRouter(tags=["eligibility"])

# Initialize managers
profile_manager = ProfileManager()
eligibility_checker = EligibilityChecker()


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "eligibility"}


@router.post("/profile/create")
async def create_profile(profile_data: Dict[str, Any] = Body(...)):
    """
    Create a new candidate profile.
    
    Request body example:
    ```json
    {
        "name": "Rahul Sharma",
        "date_of_birth": "1995-06-15",
        "gender": "male",
        "category": "obc",
        "is_pwd": false,
        "disability_type": "none",
        "is_ex_serviceman": false,
        "domicile_state": "Maharashtra",
        "qualifications": [
            {
                "level": "bachelors",
                "field": "Engineering",
                "institution": "University of Mumbai",
                "year_of_completion": 2018,
                "percentage": 75.5
            }
        ],
        "work_experience_years": 3.5
    }
    ```
    """
    try:
        profile = profile_manager.create_profile(profile_data)
        logger.info(f"Profile created: {profile.name}")
        
        return {
            "success": True,
            "message": f"Profile created for {profile.name}",
            "profile": profile.dict()
        }
    
    except Exception as e:
        logger.error(f"Profile creation failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/profile/{name}")
async def get_profile(name: str):
    """Get candidate profile by name."""
    profile = profile_manager.get_profile(name)
    
    if not profile:
        raise HTTPException(status_code=404, detail=f"Profile '{name}' not found")
    
    return {
        "success": True,
        "profile": profile.dict()
    }


@router.put("/profile/{name}")
async def update_profile(name: str, updates: Dict[str, Any] = Body(...)):
    """Update existing profile."""
    try:
        profile = profile_manager.update_profile(name, updates)
        
        if not profile:
            raise HTTPException(status_code=404, detail=f"Profile '{name}' not found")
        
        return {
            "success": True,
            "message": f"Profile updated for {name}",
            "profile": profile.dict()
        }
    
    except Exception as e:
        logger.error(f"Profile update failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/profile/{name}")
async def delete_profile(name: str):
    """Delete profile."""
    success = profile_manager.delete_profile(name)
    
    if not success:
        raise HTTPException(status_code=404, detail=f"Profile '{name}' not found")
    
    return {
        "success": True,
        "message": f"Profile '{name}' deleted"
    }


@router.post("/check")
async def check_eligibility(
    request_data: Dict[str, Any] = Body(...)
):
    """
    Check candidate eligibility against job requirements.
    
    Request body example:
    ```json
    {
        "profile_data": {
            "name": "Rahul Sharma",
            "date_of_birth": "1995-06-15",
            "gender": "male",
            "category": "obc",
            ...
        },
        "rules_data": {
            "job_title": "Junior Engineer",
            "job_code": "JE-2024-001",
            "age_rule": {
                "min_age": 21,
                "max_age": 30,
                "relaxations": []
            },
            "qualification_rule": {
                "required_level": "bachelors",
                "required_fields": ["Engineering"],
                "allow_higher": true
            },
            ...
        }
    }
    ```
    """
    try:
        profile_data = request_data.get("profile_data", {})
        rules_data = request_data.get("rules_data", {})
        
        # Create profile
        profile = CandidateProfile(**profile_data)
        
        # Create rules
        rules = EligibilityRules(**rules_data)
        
        # Check eligibility
        result = eligibility_checker.check_eligibility(profile, rules)
        
        return {
            "success": True,
            "result": result.dict(),
            "summary": result.get_summary()
        }
    
    except Exception as e:
        logger.error(f"Eligibility check failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/check-multiple")
async def check_multiple_jobs(
    request_data: Dict[str, Any] = Body(...)
):
    """
    Check candidate eligibility for multiple jobs.
    
    Returns results sorted by eligibility and confidence.
    """
    try:
        profile_data = request_data.get("profile_data", {})
        jobs_rules = request_data.get("jobs_rules", [])
        
        # Create profile
        profile = CandidateProfile(**profile_data)
        
        # Create rules for each job
        rules_list = [EligibilityRules(**job_rules) for job_rules in jobs_rules]
        
        # Check eligibility for all jobs
        results = eligibility_checker.check_multiple_jobs(profile, rules_list)
        
        return {
            "success": True,
            "total_jobs": len(results),
            "eligible_jobs": sum(1 for r in results if r.eligible),
            "results": [r.dict() for r in results]
        }
    
    except Exception as e:
        logger.error(f"Multiple job eligibility check failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/check-saved-profile")
async def check_saved_profile(
    request_data: Dict[str, Any] = Body(...)
):
    """Check eligibility using a saved profile."""
    try:
        name = request_data.get("name", "")
        rules_data = request_data.get("rules_data", {})
        
        # Get saved profile
        profile = profile_manager.get_profile(name)
        
        if not profile:
            raise HTTPException(status_code=404, detail=f"Profile '{name}' not found")
        
        # Create rules
        rules = EligibilityRules(**rules_data)
        
        # Check eligibility
        result = eligibility_checker.check_eligibility(profile, rules)
        
        return {
            "success": True,
            "result": result.dict(),
            "summary": result.get_summary()
        }
    
    except Exception as e:
        logger.error(f"Eligibility check failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))



# ============================================================================
# PROVISIONS AND BENEFITS ENDPOINTS
# ============================================================================

@router.get("/provisions/age-relaxations")
async def get_age_relaxations():
    """Get all age relaxation provisions."""
    provisions = CategoryProvisions.get_age_relaxations()
    return {
        "success": True,
        "total": len(provisions),
        "provisions": [p.dict() for p in provisions]
    }


@router.get("/provisions/reservations")
async def get_reservations():
    """Get all reservation quota provisions."""
    provisions = CategoryProvisions.get_reservation_provisions()
    return {
        "success": True,
        "total": len(provisions),
        "provisions": [p.dict() for p in provisions]
    }


@router.get("/provisions/fee-concessions")
async def get_fee_concessions():
    """Get all fee concession provisions."""
    provisions = CategoryProvisions.get_fee_concessions()
    return {
        "success": True,
        "total": len(provisions),
        "provisions": [p.dict() for p in provisions]
    }


@router.get("/provisions/all")
async def get_all_provisions():
    """Get all provisions combined."""
    provisions = CategoryProvisions.get_all_provisions()
    
    # Group by provision type
    grouped = {}
    for p in provisions:
        p_type = p.provision_type
        if p_type not in grouped:
            grouped[p_type] = []
        grouped[p_type].append(p.dict())
    
    return {
        "success": True,
        "total": len(provisions),
        "grouped_by_type": grouped,
        "provisions": [p.dict() for p in provisions]
    }


@router.get("/provisions/disability/{disability_type}")
async def get_disability_provisions(disability_type: str):
    """
    Get provisions for specific disability type.
    
    Args:
        disability_type: One of: none, blindness, hearing, locomotor, intellectual, mental, multiple
    """
    try:
        dis_type = DisabilityType(disability_type.lower())
        provisions = CategoryProvisions.get_disability_provisions(dis_type)
        
        return {
            "success": True,
            "disability_type": disability_type,
            "total": len(provisions),
            "provisions": [p.dict() for p in provisions]
        }
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid disability type. Must be one of: {', '.join([d.value for d in DisabilityType])}"
        )


# ============================================================================
# DOCUMENT CHECKLIST ENDPOINTS
# ============================================================================

@router.get("/documents/sc-st")
async def get_sc_st_documents():
    """Get document checklist for SC/ST candidates."""
    documents = DocumentChecklists.get_sc_st_documents()
    return {
        "success": True,
        "category": "SC/ST",
        "total": len(documents),
        "documents": [d.dict() for d in documents]
    }


@router.get("/documents/obc")
async def get_obc_documents():
    """Get document checklist for OBC candidates."""
    documents = DocumentChecklists.get_obc_documents()
    return {
        "success": True,
        "category": "OBC",
        "total": len(documents),
        "documents": [d.dict() for d in documents]
    }


@router.get("/documents/ews")
async def get_ews_documents():
    """Get document checklist for EWS candidates."""
    documents = DocumentChecklists.get_ews_documents()
    return {
        "success": True,
        "category": "EWS",
        "total": len(documents),
        "documents": [d.dict() for d in documents]
    }


@router.get("/documents/pwd")
async def get_pwd_documents():
    """Get document checklist for PwBD candidates."""
    documents = DocumentChecklists.get_pwd_documents()
    return {
        "success": True,
        "category": "PwBD",
        "total": len(documents),
        "documents": [d.dict() for d in documents]
    }


@router.get("/documents/ex-serviceman")
async def get_ex_serviceman_documents():
    """Get document checklist for ex-serviceman."""
    documents = DocumentChecklists.get_ex_serviceman_documents()
    return {
        "success": True,
        "category": "Ex-Serviceman",
        "total": len(documents),
        "documents": [d.dict() for d in documents]
    }


@router.post("/documents/checklist")
async def get_complete_checklist(request_data: Dict[str, Any] = Body(...)):
    """
    Get complete document checklist for a candidate profile.
    
    Request body:
    ```json
    {
        "category": "obc",
        "is_pwd": false,
        "is_ex_serviceman": false
    }
    ```
    """
    try:
        category = Category(request_data.get("category", "general"))
        is_pwd = request_data.get("is_pwd", False)
        is_ex_serviceman = request_data.get("is_ex_serviceman", False)
        
        documents = DocumentChecklists.get_checklist_for_category(
            category=category,
            is_pwd=is_pwd,
            is_ex_serviceman=is_ex_serviceman
        )
        
        return {
            "success": True,
            "category": category.value,
            "is_pwd": is_pwd,
            "is_ex_serviceman": is_ex_serviceman,
            "total_documents": len(documents),
            "documents": [d.dict() for d in documents]
        }
    
    except Exception as e:
        logger.error(f"Document checklist generation failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# RESERVATION CALCULATOR ENDPOINTS
# ============================================================================

@router.get("/reservations/calculate/{total_vacancies}")
async def calculate_vacancies(total_vacancies: int):
    """
    Calculate category-wise vacancy distribution.
    
    Args:
        total_vacancies: Total number of vacancies
    """
    if total_vacancies <= 0:
        raise HTTPException(status_code=400, detail="Total vacancies must be positive")
    
    category_breakdown = ReservationCalculator.calculate_category_wise_vacancies(total_vacancies)
    pwd_breakdown = ReservationCalculator.calculate_pwd_vacancies(total_vacancies, category_breakdown)
    
    return {
        "success": True,
        "total_vacancies": total_vacancies,
        "category_wise": category_breakdown,
        "pwd_horizontal": pwd_breakdown
    }


@router.post("/reservations/check-eligibility-by-quota")
async def check_quota_eligibility(request_data: Dict[str, Any] = Body(...)):
    """
    Check if candidate can apply under specific quota.
    
    Request body:
    ```json
    {
        "category": "obc",
        "is_pwd": false,
        "applied_category": "obc"
    }
    ```
    """
    try:
        candidate_category = Category(request_data.get("category", "general"))
        is_pwd = request_data.get("is_pwd", False)
        applied_category = Category(request_data.get("applied_category", "general"))
        
        # Check if candidate can apply under applied category
        can_apply = False
        reason = ""
        
        if applied_category == Category.GENERAL:
            can_apply = True
            reason = "Anyone can apply under General (unreserved) category"
        elif candidate_category == applied_category:
            can_apply = True
            reason = f"Candidate belongs to {applied_category.value.upper()} category"
        elif applied_category == Category.EWS and candidate_category == Category.GENERAL:
            can_apply = True
            reason = "General category candidates can apply under EWS if they meet income criteria"
        else:
            can_apply = False
            reason = f"Candidate from {candidate_category.value.upper()} cannot apply under {applied_category.value.upper()} quota"
        
        # PwBD can apply across all categories
        pwd_applicable = "Yes - 4% horizontal reservation applies across all categories" if is_pwd else "No"
        
        return {
            "success": True,
            "candidate_category": candidate_category.value,
            "applied_category": applied_category.value,
            "is_pwd": is_pwd,
            "can_apply": can_apply,
            "reason": reason,
            "pwd_horizontal_reservation": pwd_applicable
        }
    
    except Exception as e:
        logger.error(f"Quota eligibility check failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


def _map_degree_level(raw_level: str) -> EducationLevel:
    """Map free-form extracted degree level text to EducationLevel enum."""
    lower = (raw_level or "").lower()
    if any(k in lower for k in ("phd", "doctor", "doctoral")):
        return EducationLevel.DOCTORATE
    if any(k in lower for k in ("master", "m.tech", "m.sc", "m.a", "m.com", "mba", "mca", "post")):
        return EducationLevel.MASTERS
    if any(k in lower for k in ("bachelor", "b.e", "b.tech", "b.sc", "b.a", "b.com", "grad", "degree")):
        return EducationLevel.BACHELORS
    if "diploma" in lower:
        return EducationLevel.DIPLOMA
    if any(k in lower for k in ("12", "intermediate", "hsc", "higher secondary")):
        return EducationLevel.INTERMEDIATE
    return EducationLevel.HIGH_SCHOOL


def _parse_cutoff_date(raw_date: Optional[str]) -> Optional[date]:
    if not raw_date:
        return None
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(raw_date.strip(), fmt).date()
        except ValueError:
            continue
    return None


def _build_rules_from_extraction(extraction_data: Dict[str, Any]) -> EligibilityRules:
    """Convert extracted RecruitmentExtraction JSON into EligibilityRules."""
    posts = extraction_data.get("posts") or []
    job_title = posts[0] if posts else (extraction_data.get("organization") or "Government Post")

    age_info = extraction_data.get("age_limit") or {}
    min_age = max(18, int(age_info.get("minimum_age") or 18))
    max_age = min(100, int(age_info.get("maximum_age") or 35))
    if max_age < min_age:
        max_age = min_age

    raw_relax = age_info.get("relaxations") or {}
    relaxations: List[AgeRelaxation] = []
    cat_map = {
        "sc": Category.SC,
        "st": Category.ST,
        "obc": Category.OBC,
        "ews": Category.EWS,
        "general": Category.GENERAL,
    }
    for k, yrs in raw_relax.items():
        cat = cat_map.get(str(k).strip().lower())
        if cat and isinstance(yrs, (int, float)) and yrs >= 0:
            relaxations.append(
                AgeRelaxation(
                    category=cat,
                    years=int(yrs),
                    description=f"{int(yrs)} years relaxation for {cat.value.upper()}",
                )
            )
    if not relaxations:
        relaxations = AgeRule.get_standard_relaxations()

    age_rule = AgeRule(
        min_age=min_age,
        max_age=max_age,
        reference_date=_parse_cutoff_date(age_info.get("cutoff_date")),
        relaxations=relaxations,
    )

    qual_info = extraction_data.get("qualification") or {}
    req_level = _map_degree_level(qual_info.get("degree_level") or "")
    qual_rule = QualificationRule(
        required_level=req_level,
        required_fields=[],  # Avoid brittle exact string matching on extracted stream names
        allow_higher=True,
    )

    return EligibilityRules(
        job_title=job_title,
        job_code=extraction_data.get("advertisement_number"),
        age_rule=age_rule,
        qualification_rule=qual_rule,
    )


@router.post("/check-document/{document_id}")
async def check_document_eligibility(
    document_id: str,
    profile_data: Dict[str, Any] = Body(...),
    db: AsyncSession = Depends(get_db_session),
):
    """Evaluate a candidate profile against an extracted recruitment document."""
    try:
        profile = CandidateProfile(**profile_data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid candidate profile: {e}")

    ext_res = await db.execute(
        select(Extraction)
        .where(Extraction.document_id == document_id)
        .order_by(Extraction.id.desc())
    )
    extraction_row = ext_res.scalar_one_or_none()
    if not extraction_row:
        raise HTTPException(
            status_code=404,
            detail=f"No extracted data found for document {document_id}. Run data extraction first.",
        )

    rules = _build_rules_from_extraction(extraction_row.extraction_data)
    result = eligibility_checker.check_eligibility(profile, rules)

    category_enum = Category(profile.category)
    documents = DocumentChecklists.get_checklist_for_category(
        category=category_enum,
        is_pwd=profile.is_pwd,
        is_ex_serviceman=profile.is_ex_serviceman,
    )

    try:
        await db.execute(
            insert(EligibilityCheck).values(
                document_id=document_id,
                candidate_profile=profile.dict(),
                overall_status="ELIGIBLE" if result.eligible else "NOT_ELIGIBLE",
                criteria_evaluations=result.rules_checked,
                required_documents=[d.name for d in documents],
                warnings=result.missing_requirements,
                recommendations=result.recommendations,
            )
        )
        await db.commit()
    except Exception as e:
        logger.warning(f"Failed to persist eligibility check: {e}")

    return {
        "success": True,
        "document_id": document_id,
        "result": result.dict(),
        "summary": result.get_summary(),
        "required_documents": [d.dict() for d in documents],
    }


_PHYSICAL_STANDARDS = {
    "capf_constable": {
        "label": "CAPF / SSC GD / SSB Constable",
        "male": {"height_cm": 170.0, "chest_unexpanded_cm": 80.0, "chest_expansion_cm": 5.0, "run_note": "5 km in 24 min"},
        "female": {"height_cm": 157.0, "chest_unexpanded_cm": None, "chest_expansion_cm": None, "run_note": "1.6 km in 8.5 min"},
        "relaxations": {"st": {"height_cm": 7.5, "chest_unexpanded_cm": 4.0}, "hill": {"height_cm": 5.0, "chest_unexpanded_cm": 2.0}},
    },
    "state_police_si": {
        "label": "State Police SI / Constable (e.g. Maharashtra Police)",
        "male": {"height_cm": 165.0, "chest_unexpanded_cm": 79.0, "chest_expansion_cm": 5.0, "run_note": "1600m run + shotput"},
        "female": {"height_cm": 155.0, "chest_unexpanded_cm": None, "chest_expansion_cm": None, "run_note": "800m run + shotput"},
        "relaxations": {"st": {"height_cm": 2.5, "chest_unexpanded_cm": 2.0}, "hill": {"height_cm": 2.5, "chest_unexpanded_cm": 2.0}},
    },
    "cds_nda_defence": {
        "label": "Indian Army / Defence Entry (General)",
        "male": {"height_cm": 157.5, "chest_unexpanded_cm": 77.0, "chest_expansion_cm": 5.0, "run_note": "2.4 km in 15 min"},
        "female": {"height_cm": 152.0, "chest_unexpanded_cm": None, "chest_expansion_cm": None, "run_note": "2.4 km in 17 min"},
        "relaxations": {"st": {"height_cm": 2.0, "chest_unexpanded_cm": 0.0}, "hill": {"height_cm": 5.0, "chest_unexpanded_cm": 0.0}},
    },
    "rpf_constable": {
        "label": "Railway Protection Force (RPF)",
        "male": {"height_cm": 165.0, "chest_unexpanded_cm": 80.0, "chest_expansion_cm": 5.0, "run_note": "1600m in 5m 45s"},
        "female": {"height_cm": 157.0, "chest_unexpanded_cm": None, "chest_expansion_cm": None, "run_note": "800m in 3m 40s"},
        "relaxations": {"st": {"height_cm": 5.0, "chest_unexpanded_cm": 3.8}, "hill": {"height_cm": 2.0, "chest_unexpanded_cm": 0.0}},
    },
}


@router.post("/physical-check")
async def check_physical_standards(payload: Dict[str, Any] = Body(...)):
    """Check Defence/Police/CAPF physical standards with ST and hill-area relaxations."""
    force_key = str(payload.get("force_type", "capf_constable"))
    spec = _PHYSICAL_STANDARDS.get(force_key)
    if not spec:
        raise HTTPException(status_code=400, detail=f"Unknown force_type: {force_key}")

    gender = str(payload.get("gender", "male")).lower()
    if gender not in ("male", "female"):
        gender = "male"

    base = spec[gender]
    category = str(payload.get("category", "general")).lower()
    is_hill_area = bool(payload.get("is_hill_area", False))

    height_relax = 0.0
    chest_relax = 0.0
    if category == "st":
        height_relax = max(height_relax, spec["relaxations"]["st"]["height_cm"])
        chest_relax = max(chest_relax, spec["relaxations"]["st"]["chest_unexpanded_cm"])
    if is_hill_area:
        height_relax = max(height_relax, spec["relaxations"]["hill"]["height_cm"])
        chest_relax = max(chest_relax, spec["relaxations"]["hill"]["chest_unexpanded_cm"])

    req_height = round(base["height_cm"] - height_relax, 1)
    height_cm = float(payload.get("height_cm") or 0)
    weight_kg = float(payload.get("weight_kg") or 0)

    checks = [
        {
            "metric": "Height",
            "required": f">= {req_height} cm",
            "candidate": f"{height_cm} cm",
            "eligible": height_cm >= req_height,
            "relaxation_cm": height_relax,
        }
    ]

    if gender == "male" and base["chest_unexpanded_cm"] is not None:
        req_chest = round(base["chest_unexpanded_cm"] - chest_relax, 1)
        req_exp = base["chest_expansion_cm"]
        chest_unexp = float(payload.get("chest_unexpanded_cm") or 0)
        chest_exp = float(payload.get("chest_expanded_cm") or 0)
        expansion = round(chest_exp - chest_unexp, 1)
        checks.append({
            "metric": "Chest (Unexpanded)",
            "required": f">= {req_chest} cm",
            "candidate": f"{chest_unexp} cm",
            "eligible": chest_unexp >= req_chest,
            "relaxation_cm": chest_relax,
        })
        checks.append({
            "metric": "Chest Expansion",
            "required": f">= {req_exp} cm",
            "candidate": f"{expansion} cm",
            "eligible": expansion >= req_exp,
            "relaxation_cm": 0.0,
        })

    bmi = round(weight_kg / ((height_cm / 100.0) ** 2), 1) if height_cm > 0 and weight_kg > 0 else None
    if bmi is not None:
        checks.append({
            "metric": "BMI (Proportionate Weight)",
            "required": "18.0 - 25.0 kg/m² (advisory)",
            "candidate": f"{bmi} kg/m²",
            "eligible": 17.5 <= bmi <= 27.0,
            "relaxation_cm": 0.0,
        })

    return {
        "success": True,
        "force_type": force_key,
        "force_label": spec["label"],
        "eligible": all(c["eligible"] for c in checks),
        "checks": checks,
        "pet_benchmark": base["run_note"],
        "bmi": bmi,
    }
