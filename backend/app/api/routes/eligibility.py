"""
BharatGov AI - Eligibility API Routes

Endpoints for candidate profile management and eligibility checking.
"""

from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict, Any
from datetime import date
from loguru import logger

from app.core.eligibility import (
    CandidateProfile,
    ProfileManager,
    EligibilityChecker,
    EligibilityRules,
    EligibilityResult,
    AgeRule,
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

router = APIRouter(prefix="/eligibility", tags=["eligibility"])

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
