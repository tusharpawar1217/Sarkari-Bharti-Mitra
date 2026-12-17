"""
BharatGov AI - Job Radar, Profile Matching, Backup Pathways & Comparison Routes

Combines source registry portals, active exam tracks, and uploaded documents
for personalized discovery (inspired by SarkariGPS, GovFitAI, and GovtJobsAI).
"""

from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Document, Extraction, get_db_session
from app.core.discovery.sources import SourceRegistry
from app.core.eligibility import (
    AgeRule,
    CandidateProfile,
    Category,
    DocumentChecklists,
    EligibilityChecker,
    EligibilityRules,
    QualificationRule,
)
from app.core.eligibility.profile import EducationLevel

router = APIRouter()
_checker = EligibilityChecker()


# Reference catalog of major central, state, defence, banking, and PSU tracks
_EXAM_CATALOG: List[Dict[str, Any]] = [
    {
        "job_id": "upsc_cse",
        "title": "UPSC Civil Services (IAS / IPS / IFS)",
        "organization": "Union Public Service Commission (UPSC)",
        "sector": "Civil Services",
        "level": "Central",
        "state": "All India",
        "min_age": 21,
        "max_age": 32,
        "required_level": EducationLevel.BACHELORS,
        "required_fields": [],
        "vacancies": 1056,
        "pay_level": "Pay Level 10 (₹56,100 - ₹1,77,500)",
        "starting_gross": "₹95,000+/mo",
        "application_window": "Feb - Mar (Annual)",
        "selection_stages": ["Prelims (GS + CSAT)", "Mains (9 Papers)", "Personality Test"],
        "syllabus_tags": ["Polity", "Economy", "History", "Geography", "Environment", "Current Affairs", "Ethics"],
        "competition": "Very High",
        "career_growth": "SDM/ASP → DM/SP → Secretary / DGP",
        "official_url": "https://www.upsc.gov.in",
        "attempt_limit": {"general": 6, "ews": 6, "obc": 9, "sc": None, "st": None},
    },
    {
        "job_id": "upsc_capf",
        "title": "UPSC CAPF (Assistant Commandant)",
        "organization": "Union Public Service Commission (UPSC)",
        "sector": "Defence & CAPF",
        "level": "Central",
        "state": "All India",
        "min_age": 20,
        "max_age": 25,
        "required_level": EducationLevel.BACHELORS,
        "required_fields": [],
        "vacancies": 506,
        "pay_level": "Pay Level 10 (₹56,100 - ₹1,77,500)",
        "starting_gross": "₹90,000+/mo",
        "application_window": "Apr - May (Annual)",
        "selection_stages": ["Written (Paper I & II)", "PET / PST", "Interview"],
        "syllabus_tags": ["Polity", "Economy", "History", "Geography", "Science", "Essay", "Current Affairs"],
        "competition": "Moderate-High",
        "career_growth": "AC → DC → 2IC → Commandant → IG",
        "official_url": "https://www.upsc.gov.in",
        "physical_required": True,
    },
    {
        "job_id": "ssc_cgl",
        "title": "SSC Combined Graduate Level (CGL)",
        "organization": "Staff Selection Commission (SSC)",
        "sector": "Central Clerical & Inspector",
        "level": "Central",
        "state": "All India",
        "min_age": 18,
        "max_age": 30,
        "required_level": EducationLevel.BACHELORS,
        "required_fields": [],
        "vacancies": 17727,
        "pay_level": "Pay Level 4 to 8 (₹25,500 - ₹1,51,100)",
        "starting_gross": "₹45,000 - ₹80,000/mo",
        "application_window": "Jun - Jul (Annual)",
        "selection_stages": ["Tier-I CBT", "Tier-II CBT + Typing/DEST"],
        "syllabus_tags": ["Quantitative Aptitude", "Reasoning", "English", "General Awareness", "Computer"],
        "competition": "High",
        "career_growth": "ASO/Inspector → Section Officer → Under Secretary",
        "official_url": "https://ssc.gov.in",
    },
    {
        "job_id": "ssc_gd",
        "title": "SSC GD Constable (BSF / CISF / CRPF / SSB)",
        "organization": "Staff Selection Commission (SSC)",
        "sector": "Defence & CAPF",
        "level": "Central",
        "state": "All India",
        "min_age": 18,
        "max_age": 23,
        "required_level": EducationLevel.HIGH_SCHOOL,
        "required_fields": [],
        "vacancies": 39481,
        "pay_level": "Pay Level 3 (₹21,700 - ₹69,100)",
        "starting_gross": "₹35,000+/mo",
        "application_window": "Sep - Oct (Annual)",
        "selection_stages": ["CBT Exam", "PET / PST", "Medical Examination"],
        "syllabus_tags": ["Reasoning", "General Awareness", "Elementary Maths", "English/Hindi"],
        "competition": "High",
        "career_growth": "Constable → Head Constable → ASI → SI",
        "official_url": "https://ssc.gov.in",
        "physical_required": True,
    },
    {
        "job_id": "rrb_ntpc",
        "title": "RRB NTPC (Station Master / Goods Guard / Clerk)",
        "organization": "Railway Recruitment Board (RRB)",
        "sector": "Railways",
        "level": "Central",
        "state": "All India",
        "min_age": 18,
        "max_age": 33,
        "required_level": EducationLevel.INTERMEDIATE,
        "required_fields": [],
        "vacancies": 11558,
        "pay_level": "Pay Level 2 to 6 (₹19,900 - ₹1,12,400)",
        "starting_gross": "₹35,000 - ₹62,000/mo",
        "application_window": "Sep - Oct",
        "selection_stages": ["CBT-1", "CBT-2", "CBAT / Typing Skill Test", "DV & Medical"],
        "syllabus_tags": ["Mathematics", "Reasoning", "General Awareness", "Current Affairs"],
        "competition": "High",
        "career_growth": "Station Master → Traffic Inspector → ACM (Gazetted)",
        "official_url": "https://www.rrbcdg.gov.in",
    },
    {
        "job_id": "ibps_po",
        "title": "IBPS Probationary Officer (PO / MT)",
        "organization": "Institute of Banking Personnel Selection (IBPS)",
        "sector": "Banking",
        "level": "Central",
        "state": "All India",
        "min_age": 20,
        "max_age": 30,
        "required_level": EducationLevel.BACHELORS,
        "required_fields": [],
        "vacancies": 4455,
        "pay_level": "JMGS-I (Basic ₹48,480 + Allowances)",
        "starting_gross": "₹72,000+/mo",
        "application_window": "Aug (Annual)",
        "selection_stages": ["Prelims", "Mains + Descriptive", "Interview"],
        "syllabus_tags": ["Quantitative Aptitude", "Reasoning", "English", "Banking Awareness", "Current Affairs"],
        "competition": "Moderate-High",
        "career_growth": "PO → Manager → Senior Manager → AGM → GM",
        "official_url": "https://www.ibps.in",
    },
    {
        "job_id": "mpsc_rajyaseva",
        "title": "MPSC State Services (Rajyaseva)",
        "organization": "Maharashtra Public Service Commission (MPSC)",
        "sector": "State PSC",
        "level": "State",
        "state": "Maharashtra",
        "min_age": 19,
        "max_age": 38,
        "required_level": EducationLevel.BACHELORS,
        "required_fields": [],
        "vacancies": 524,
        "pay_level": "S-20 (₹56,100 - ₹1,77,500)",
        "starting_gross": "₹85,000+/mo",
        "application_window": "Jan - Feb (Annual)",
        "selection_stages": ["Prelims", "Mains", "Interview"],
        "syllabus_tags": ["Polity", "Economy", "History", "Geography", "Maharashtra GK", "Marathi/English"],
        "competition": "High",
        "career_growth": "Dy. Collector / DySP → Additional Collector → IAS (Promoted)",
        "official_url": "https://mpsc.gov.in",
    },
    {
        "job_id": "mpsc_combine",
        "title": "MPSC Group B & C Combined (PSI / STI / ASO)",
        "organization": "Maharashtra Public Service Commission (MPSC)",
        "sector": "State PSC",
        "level": "State",
        "state": "Maharashtra",
        "min_age": 18,
        "max_age": 38,
        "required_level": EducationLevel.BACHELORS,
        "required_fields": [],
        "vacancies": 800,
        "pay_level": "S-14 to S-15 (₹38,600 - ₹1,32,300)",
        "starting_gross": "₹60,000+/mo",
        "application_window": "Mar - Apr (Annual)",
        "selection_stages": ["Combined Prelims", "Mains", "Physical (PSI only)"],
        "syllabus_tags": ["Polity", "Economy", "History", "Geography", "Science", "Reasoning", "Current Affairs"],
        "competition": "Moderate-High",
        "career_growth": "PSI/STI/ASO → PI / State Tax Officer / Section Officer",
        "official_url": "https://mpsc.gov.in",
    },
    {
        "job_id": "gate_psu",
        "title": "PSU Graduate Engineer Trainee (ONGC / IOCL / NTPC via GATE)",
        "organization": "Maharatna PSUs",
        "sector": "PSU & Engineering",
        "level": "Central",
        "state": "All India",
        "min_age": 21,
        "max_age": 28,
        "required_level": EducationLevel.BACHELORS,
        "required_fields": ["Engineering", "Technology"],
        "vacancies": 1400,
        "pay_level": "E2 Grade (₹60,000 - ₹1,80,000)",
        "starting_gross": "₹1,10,000+/mo",
        "application_window": "Aug - Sep (GATE) / Post-GATE",
        "selection_stages": ["GATE Score", "Group Discussion / Interview", "Medical"],
        "syllabus_tags": ["Core Engineering", "Engineering Maths", "General Aptitude"],
        "competition": "Moderate",
        "career_growth": "E2 Engineer → Manager → Chief Manager → GM → Director",
        "official_url": "https://gate2026.iitg.ac.in",
    },
    {
        "job_id": "ssc_chsl",
        "title": "SSC Combined Higher Secondary Level (LDC / JSA / DEO)",
        "organization": "Staff Selection Commission (SSC)",
        "sector": "Central Clerical & Inspector",
        "level": "Central",
        "state": "All India",
        "min_age": 18,
        "max_age": 27,
        "required_level": EducationLevel.INTERMEDIATE,
        "required_fields": [],
        "vacancies": 3712,
        "pay_level": "Pay Level 2 to 5 (₹19,900 - ₹92,300)",
        "starting_gross": "₹34,000 - ₹48,000/mo",
        "application_window": "Apr - May (Annual)",
        "selection_stages": ["Tier-I CBT", "Tier-II CBT + Skill/Typing Test"],
        "syllabus_tags": ["Quantitative Aptitude", "Reasoning", "English", "General Awareness", "Computer"],
        "competition": "High",
        "career_growth": "LDC → UDC → ASO (via Departmental Exam)",
        "official_url": "https://ssc.gov.in",
    },
]


_BACKUP_PATHWAYS: Dict[str, List[Dict[str, Any]]] = {
    "upsc_cse": [
        {"job_id": "mpsc_rajyaseva", "overlap_pct": 88, "reason": "Nearly identical GS syllabus (Polity, Economy, History, Geography) with state focus"},
        {"job_id": "upsc_capf", "overlap_pct": 82, "reason": "Same UPSC Paper-I GS & Essay style with lower cutoff competition"},
        {"job_id": "mpsc_combine", "overlap_pct": 74, "reason": "Strong GS overlap and much higher annual selection ratio"},
    ],
    "ssc_cgl": [
        {"job_id": "ssc_chsl", "overlap_pct": 92, "reason": "Identical 4-subject Tier-I/II pattern (Quant, Reasoning, English, GA)"},
        {"job_id": "rrb_ntpc", "overlap_pct": 78, "reason": "Shared Maths, Reasoning, and General Awareness without English section"},
        {"job_id": "ibps_po", "overlap_pct": 68, "reason": "Overlapping Quant, Reasoning, and English speed skills"},
    ],
    "ibps_po": [
        {"job_id": "ssc_cgl", "overlap_pct": 70, "reason": "Quant, Reasoning, and English comprehension directly transfer"},
        {"job_id": "rrb_ntpc", "overlap_pct": 65, "reason": "Arithmetic & Reasoning foundation matches RRB CBT stages"},
    ],
    "mpsc_rajyaseva": [
        {"job_id": "mpsc_combine", "overlap_pct": 86, "reason": "Shared Maharashtra Polity, Economy, Geography, and History base"},
        {"job_id": "upsc_cse", "overlap_pct": 84, "reason": "Compatible UPSC descriptive & GS preparation"},
        {"job_id": "upsc_capf", "overlap_pct": 76, "reason": "Strong GS and essay overlap for Group-A gazetted officer entry"},
    ],
    "gate_psu": [
        {"job_id": "rrb_ntpc", "overlap_pct": 55, "reason": "Technical graduates perform strongly in Aptitude & CBT-2 reasoning"},
        {"job_id": "ssc_cgl", "overlap_pct": 58, "reason": "Strong engineering math translates quickly to Tier-I/II Quant"},
    ],
}


def _rules_from_catalog_item(item: Dict[str, Any]) -> EligibilityRules:
    age_rule = AgeRule(
        min_age=max(18, int(item["min_age"])),
        max_age=min(100, int(item["max_age"])),
        relaxations=AgeRule.get_standard_relaxations(),
    )
    qual_rule = QualificationRule(
        required_level=item["required_level"],
        required_fields=item.get("required_fields", []),
        allow_higher=True,
    )
    return EligibilityRules(
        job_title=item["title"],
        job_code=item["job_id"].upper(),
        age_rule=age_rule,
        qualification_rule=qual_rule,
    )


def _match_score(eligible: bool, age_check: Dict[str, Any], qual_check: Dict[str, Any], state_match: bool) -> int:
    score = 0
    if qual_check.get("eligible"):
        score += 45
    if age_check.get("eligible"):
        score += 40
    else:
        # Partial credit if within 2 years of max age
        eff_max = age_check.get("effective_max_age") or 0
        cand_age = age_check.get("age") or 0
        if cand_age and eff_max and cand_age - eff_max <= 2:
            score += 15
    if state_match:
        score += 15
    if eligible:
        return max(score, 85)
    return min(score, 74)


@router.get("/catalog")
async def get_job_catalog(
    sector: Optional[str] = None,
    state: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db_session),
):
    """Return active government exam catalog, official source portals, and extracted PDF notices."""
    jobs = list(_EXAM_CATALOG)

    # Include user-uploaded extracted PDFs in the radar
    try:
        res = await db.execute(
            select(Document, Extraction)
            .join(Extraction, Extraction.document_id == Document.id)
            .order_by(Document.created_at.desc())
        )
        for doc, ext in res.all():
            data = ext.extraction_data or {}
            age_info = data.get("age_limit") or {}
            vac_info = data.get("vacancies") or {}
            posts = data.get("posts") or []
            jobs.insert(0, {
                "job_id": doc.id,
                "title": posts[0] if posts else doc.filename,
                "organization": data.get("organization") or "Uploaded Notification",
                "sector": "Uploaded PDF",
                "level": "Notification",
                "state": "All India",
                "min_age": max(18, int(age_info.get("minimum_age") or 18)),
                "max_age": min(100, int(age_info.get("maximum_age") or 35)),
                "required_level": EducationLevel.BACHELORS,
                "required_fields": [],
                "vacancies": int(vac_info.get("total") or 0),
                "pay_level": "As per Official Notification",
                "starting_gross": "See PDF",
                "application_window": (data.get("important_dates") or [{}])[0].get("date", "See PDF") if data.get("important_dates") else "See PDF",
                "selection_stages": (data.get("selection_process") or {}).get("stages") or [],
                "syllabus_tags": ["Uploaded Notice"],
                "competition": "Check Notice",
                "career_growth": "As per recruitment rules",
                "official_url": data.get("application_link") or data.get("official_website") or "",
                "is_uploaded": True,
            })
    except Exception as e:
        logger.warning(f"Could not include uploaded PDFs in catalog: {e}")

    filtered = []
    q = (search or "").strip().lower()
    for job in jobs:
        if sector and sector != "All" and job["sector"].lower() != sector.lower():
            continue
        if state and state != "All" and job["state"].lower() not in (state.lower(), "all india"):
            continue
        if q and q not in job["title"].lower() and q not in job["organization"].lower() and q not in job["sector"].lower():
            continue
        serializable = dict(job)
        lvl = serializable.get("required_level")
        if isinstance(lvl, EducationLevel):
            serializable["required_level"] = lvl.value
        filtered.append(serializable)

    sources = [s.dict() for s in SourceRegistry.get_all_sources()]
    sectors = sorted({j["sector"] for j in jobs})
    return {
        "total": len(filtered),
        "sectors": sectors,
        "jobs": filtered,
        "official_portals": sources,
    }


@router.post("/match")
async def match_jobs_for_profile(
    profile_data: Dict[str, Any] = Body(...),
    db: AsyncSession = Depends(get_db_session),
):
    """Score and rank government exams and uploaded notices against a candidate profile."""
    try:
        profile = CandidateProfile(**profile_data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid candidate profile: {e}")

    catalog_res = await get_job_catalog(db=db)
    matches = []

    for raw_job in catalog_res["jobs"]:
        item = dict(raw_job)
        if isinstance(item.get("required_level"), str):
            item["required_level"] = EducationLevel(item["required_level"])

        rules = _rules_from_catalog_item(item)
        result = _checker.check_eligibility(profile, rules)

        age_check = next((r for r in result.rules_checked if r.get("rule_type") == "age"), {})
        qual_check = next((r for r in result.rules_checked if r.get("rule_type") == "qualification"), {})

        state_match = (
            item["state"] == "All India"
            or not profile.domicile_state
            or profile.domicile_state.strip().lower() == item["state"].strip().lower()
        )
        overall_eligible = result.eligible and state_match
        score = _match_score(overall_eligible, age_check, qual_check, state_match)

        eff_max = age_check.get("effective_max_age", item["max_age"])
        cand_age = age_check.get("age", 0)
        years_remaining = max(0, eff_max - cand_age) if overall_eligible or cand_age <= eff_max else 0

        item["required_level"] = item["required_level"].value
        matches.append({
            **item,
            "eligible": overall_eligible,
            "match_score": score,
            "candidate_age": cand_age,
            "effective_max_age": eff_max,
            "relaxation_years": age_check.get("relaxation_applied", 0),
            "years_remaining": years_remaining,
            "missing_requirements": result.missing_requirements + ([] if state_match else [f"Domicile state restricted to {item['state']}"]),
            "recommendations": result.recommendations,
        })

    matches.sort(key=lambda m: (m["eligible"], m["match_score"], m["vacancies"]), reverse=True)

    category_enum = Category(profile.category)
    checklist = DocumentChecklists.get_checklist_for_category(
        category=category_enum,
        is_pwd=profile.is_pwd,
        is_ex_serviceman=profile.is_ex_serviceman,
    )

    return {
        "candidate_name": profile.name,
        "total_evaluated": len(matches),
        "eligible_count": sum(1 for m in matches if m["eligible"]),
        "matches": matches,
        "required_documents": [d.dict() for d in checklist],
    }


@router.get("/pathways/{job_id}")
async def get_backup_pathways(job_id: str):
    """Return parallel backup exam pathways with syllabus overlap percentages."""
    catalog_map = {j["job_id"]: j for j in _EXAM_CATALOG}
    primary = catalog_map.get(job_id)
    if not primary:
        raise HTTPException(status_code=404, detail=f"Exam '{job_id}' not found in catalog")

    raw_backups = _BACKUP_PATHWAYS.get(job_id, [])
    if not raw_backups:
        # Compute tag overlap fallback against all other catalog items
        p_tags = set(t.lower() for t in primary["syllabus_tags"])
        computed = []
        for other_id, other in catalog_map.items():
            if other_id == job_id:
                continue
            o_tags = set(t.lower() for t in other["syllabus_tags"])
            overlap = int(round((len(p_tags & o_tags) / max(1, len(p_tags | o_tags))) * 100))
            if overlap > 0:
                computed.append({
                    "job_id": other_id,
                    "overlap_pct": min(95, max(35, overlap + 20)),
                    "reason": f"Shares syllabus topics: {', '.join(sorted(p_tags & o_tags)) or other['sector']}",
                })
        computed.sort(key=lambda x: x["overlap_pct"], reverse=True)
        raw_backups = computed[:3]

    pathways = []
    for entry in raw_backups:
        target = catalog_map.get(entry["job_id"])
        if target:
            serializable = dict(target)
            serializable["required_level"] = target["required_level"].value
            pathways.append({
                **serializable,
                "overlap_pct": entry["overlap_pct"],
                "overlap_reason": entry["reason"],
            })

    primary_out = dict(primary)
    primary_out["required_level"] = primary["required_level"].value
    return {"primary": primary_out, "backup_pathways": pathways}


@router.post("/compare")
async def compare_jobs(job_ids: List[str] = Body(..., embed=True)):
    """Side-by-side comparison matrix for 2-4 government exams."""
    if len(job_ids) < 2 or len(job_ids) > 4:
        raise HTTPException(status_code=400, detail="Select between 2 and 4 jobs to compare")

    catalog_map = {j["job_id"]: j for j in _EXAM_CATALOG}
    selected = []
    for jid in job_ids:
        item = catalog_map.get(jid)
        if item:
            copy = dict(item)
            copy["required_level"] = item["required_level"].value
            selected.append(copy)

    if len(selected) < 2:
        raise HTTPException(status_code=404, detail="Not enough valid catalog jobs found to compare")

    return {"count": len(selected), "jobs": selected}


def _offset_date(days: int) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


def _build_notifications_feed() -> List[Dict[str, Any]]:
    """Build structured government job notifications across jobs, admit cards, results, and answer keys."""
    return [
        {
            "notification_id": "notif_ssc_gd_2026",
            "board_type": "latest_jobs",
            "title": "SSC GD Constable (BSF, CISF, CRPF, SSB, ITBP, AR) Recruitment",
            "organization": "Staff Selection Commission (SSC)",
            "advt_no": "F.No. HQ-PPII03/12/2026-PP_II",
            "sector": "Defence & CAPF",
            "state": "All India",
            "qualification_level": "high_school",
            "qualification_label": "10th Pass (Matriculation)",
            "vacancies": 39481,
            "vacancy_breakdown": {"UR": 16590, "OBC": 8720, "SC": 5920, "ST": 4310, "EWS": 3941},
            "min_age": 18,
            "max_age": 23,
            "fee": {"general_obc_ews": 100, "sc_st_female": 0},
            "pay_scale": "Pay Level 3 (₹21,700 - ₹69,100)",
            "start_date": _offset_date(-12),
            "last_date": _offset_date(18),
            "exam_date": _offset_date(68),
            "selection_stages": ["Computer Based Exam (CBE)", "Physical Efficiency & Standard Test (PET/PST)", "Medical Exam"],
            "highlights": ["10th pass candidates eligible", "Age relaxation: +3 yrs OBC, +5 yrs SC/ST", "Exam conducted in 13 regional languages including Hindi & Marathi"],
            "official_url": "https://ssc.gov.in",
            "is_new": True,
            "physical_required": True,
        },
        {
            "notification_id": "notif_rrb_ntpc_2026",
            "board_type": "latest_jobs",
            "title": "RRB NTPC Graduate & Under-Graduate Level Recruitment",
            "organization": "Railway Recruitment Board (RRB)",
            "advt_no": "CEN 05/2026 & 06/2026",
            "sector": "Railways",
            "state": "All India",
            "qualification_level": "intermediate",
            "qualification_label": "12th Pass / Graduate",
            "vacancies": 11558,
            "vacancy_breakdown": {"UR": 4910, "OBC": 3080, "SC": 1730, "ST": 870, "EWS": 968},
            "min_age": 18,
            "max_age": 33,
            "fee": {"general_obc_ews": 500, "sc_st_female": 250},
            "pay_scale": "Pay Level 2 to 6 (₹19,900 - ₹1,12,400)",
            "start_date": _offset_date(-8),
            "last_date": _offset_date(22),
            "exam_date": _offset_date(85),
            "selection_stages": ["CBT Stage 1", "CBT Stage 2", "Typing Skill / CBAT", "Document Verification"],
            "highlights": ["Fee refund after appearing in CBT-1 (₹400 UR / ₹250 Reserved)", "Covers Station Master, Goods Train Manager, Senior Clerk"],
            "official_url": "https://www.rrbcdg.gov.in",
            "is_new": True,
            "physical_required": False,
        },
        {
            "notification_id": "notif_mpsc_combine_2026",
            "board_type": "latest_jobs",
            "title": "MPSC Maharashtra Group B & C Services Combined Exam (PSI / STI / ASO)",
            "organization": "Maharashtra Public Service Commission (MPSC)",
            "advt_no": "MPSC-048/2026",
            "sector": "State PSC",
            "state": "Maharashtra",
            "qualification_level": "bachelors",
            "qualification_label": "Any Bachelor's Degree + Marathi Knowledge",
            "vacancies": 820,
            "vacancy_breakdown": {"UR": 310, "OBC": 195, "SC": 110, "ST": 75, "EWS": 82},
            "min_age": 18,
            "max_age": 38,
            "fee": {"general_obc_ews": 394, "sc_st_female": 294},
            "pay_scale": "S-14 to S-15 (₹38,600 - ₹1,32,300)",
            "start_date": _offset_date(-5),
            "last_date": _offset_date(14),
            "exam_date": _offset_date(60),
            "selection_stages": ["Combined Prelims", "Mains Paper I & II", "Physical Test & Interview (PSI)"],
            "highlights": ["Maharashtra domicile & Marathi proficiency required", "High overlap with Rajyaseva GS syllabus"],
            "official_url": "https://mpsc.gov.in",
            "is_new": True,
            "physical_required": False,
        },
        {
            "notification_id": "notif_ibps_clerk_2026",
            "board_type": "latest_jobs",
            "title": "IBPS Clerk / Customer Service Associate (11 Public Sector Banks)",
            "organization": "Institute of Banking Personnel Selection (IBPS)",
            "advt_no": "CRP Clerks-XV",
            "sector": "Banking",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Any Graduate + Computer Literacy",
            "vacancies": 6128,
            "vacancy_breakdown": {"UR": 2650, "OBC": 1590, "SC": 910, "ST": 420, "EWS": 558},
            "min_age": 20,
            "max_age": 28,
            "fee": {"general_obc_ews": 850, "sc_st_female": 175},
            "pay_scale": "₹24,050 - ₹64,480 (12th Bipartite Settlement)",
            "start_date": _offset_date(-14),
            "last_date": _offset_date(5),
            "exam_date": _offset_date(42),
            "selection_stages": ["Online Prelims (100 Marks)", "Online Mains (200 Marks)", "Local Language Proficiency Test"],
            "highlights": ["Closing soon — only 5 days left to apply", "No interview stage; final merit purely on Mains score"],
            "official_url": "https://www.ibps.in",
            "is_new": False,
            "physical_required": False,
        },
        {
            "notification_id": "notif_ongc_gt_2026",
            "board_type": "latest_jobs",
            "title": "ONGC Graduate Trainee (Engineering & Geo-Sciences)",
            "organization": "Oil and Natural Gas Corporation (ONGC)",
            "advt_no": "ONGC/GT/2026/02",
            "sector": "PSU & Engineering",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "B.E. / B.Tech / M.Sc with 60% Marks",
            "vacancies": 640,
            "vacancy_breakdown": {"UR": 262, "OBC": 172, "SC": 96, "ST": 48, "EWS": 62},
            "min_age": 21,
            "max_age": 30,
            "fee": {"general_obc_ews": 300, "sc_st_female": 0},
            "pay_scale": "E1 Level (₹60,000 - ₹1,80,000, CTC ~₹22 LPA)",
            "start_date": _offset_date(-6),
            "last_date": _offset_date(25),
            "exam_date": _offset_date(70),
            "selection_stages": ["GATE Score Shortlisting", "Personal Interview", "Medical Fitness"],
            "highlights": ["Maharatna PSU executive entry", "Zero application fee for SC/ST/PwBD"],
            "official_url": "https://ongcindia.com",
            "is_new": True,
            "physical_required": False,
        },
        {
            "notification_id": "notif_mahapolic_2026",
            "board_type": "latest_jobs",
            "title": "Maharashtra Police Constable & SRPF Recruitment",
            "organization": "Maharashtra State Police",
            "advt_no": "MHPOL/CONST/2026",
            "sector": "Defence & CAPF",
            "state": "Maharashtra",
            "qualification_level": "intermediate",
            "qualification_label": "12th Pass (HSC)",
            "vacancies": 14500,
            "vacancy_breakdown": {"UR": 5510, "OBC": 2755, "SC": 1885, "ST": 1015, "EWS": 1450},
            "min_age": 18,
            "max_age": 28,
            "fee": {"general_obc_ews": 450, "sc_st_female": 350},
            "pay_scale": "₹21,700 - ₹69,100 + Allowances",
            "start_date": _offset_date(-9),
            "last_date": _offset_date(11),
            "exam_date": _offset_date(50),
            "selection_stages": ["Physical Ground Test (50 Marks)", "Written Exam (100 Marks)", "Document Verification"],
            "highlights": ["12th pass candidates eligible", "District-wise single application allowed"],
            "official_url": "https://policerecruitment2026.mahait.org",
            "is_new": True,
            "physical_required": True,
        },
        # --- EXPIRED NOTIFICATIONS (Deadline Passed) ---
        {
            "notification_id": "notif_ssc_cgl_2025_expired",
            "board_type": "latest_jobs",
            "title": "SSC Combined Graduate Level (CGL) Tier-I 2025",
            "organization": "Staff Selection Commission (SSC)",
            "advt_no": "SSC-CGL-2025",
            "sector": "Central Clerical & Inspector",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Any Bachelor's Degree",
            "vacancies": 17727,
            "vacancy_breakdown": {"UR": 7510, "OBC": 4680, "SC": 3180, "ST": 1590, "EWS": 1767},
            "min_age": 18,
            "max_age": 30,
            "fee": {"general_obc_ews": 100, "sc_st_female": 0},
            "pay_scale": "Pay Level 4-8 (₹25,500 - ₹1,51,100)",
            "start_date": _offset_date(-45),
            "last_date": _offset_date(-10),
            "exam_date": _offset_date(30),
            "selection_stages": ["Tier-I CBT", "Tier-II CBT", "Typing/DEST"],
            "highlights": ["Application deadline passed", "Exam scheduled next month"],
            "official_url": "https://ssc.gov.in",
            "is_new": False,
            "physical_required": False,
            "is_expired": True,
        },
        {
            "notification_id": "notif_upsc_nda_2025_expired",
            "board_type": "latest_jobs",
            "title": "UPSC NDA & NA Examination (I) 2025",
            "organization": "Union Public Service Commission (UPSC)",
            "advt_no": "NDA-NA (I) 2025",
            "sector": "Defence & CAPF",
            "state": "All India",
            "qualification_level": "intermediate",
            "qualification_label": "12th Pass (For Army) / 12th PCM (For Navy/Air Force)",
            "vacancies": 404,
            "vacancy_breakdown": {"Army": 208, "Navy": 55, "Air Force": 141},
            "min_age": 16,
            "max_age": 19,
            "fee": {"general_obc_ews": 100, "sc_st_female": 0},
            "pay_scale": "₹56,100 - ₹1,77,500 (Post Training)",
            "start_date": _offset_date(-50),
            "last_date": _offset_date(-25),
            "exam_date": _offset_date(-5),
            "selection_stages": ["Written Exam (Maths + GAT)", "SSB Interview", "Medical Examination"],
            "highlights": ["Deadline passed", "Exam already conducted", "Results awaited"],
            "official_url": "https://www.upsc.gov.in",
            "is_new": False,
            "physical_required": True,
            "is_expired": True,
        },
        {
            "notification_id": "notif_rrb_alp_2025_expired",
            "board_type": "latest_jobs",
            "title": "RRB Assistant Loco Pilot (ALP) & Technician Recruitment 2025",
            "organization": "Railway Recruitment Board (RRB)",
            "advt_no": "CEN 01/2025",
            "sector": "Railways",
            "state": "All India",
            "qualification_level": "diploma",
            "qualification_label": "10th + ITI / Diploma in Engineering",
            "vacancies": 5696,
            "vacancy_breakdown": {"UR": 2410, "OBC": 1510, "SC": 850, "ST": 428, "EWS": 498},
            "min_age": 18,
            "max_age": 30,
            "fee": {"general_obc_ews": 500, "sc_st_female": 250},
            "pay_scale": "Pay Level 2 (₹19,900 - ₹63,200)",
            "start_date": _offset_date(-60),
            "last_date": _offset_date(-30),
            "exam_date": _offset_date(15),
            "selection_stages": ["CBT Stage 1", "CBT Stage 2", "CBAT", "Document Verification", "Medical Exam"],
            "highlights": ["Application closed", "Stage 1 exam scheduled soon"],
            "official_url": "https://www.rrbcdg.gov.in",
            "is_new": False,
            "physical_required": False,
            "is_expired": True,
        },
        # --- MORE EXPIRED NOTIFICATIONS (Past Year) ---
        {
            "notification_id": "notif_ibps_clerk_nov2025_expired",
            "board_type": "latest_jobs",
            "title": "IBPS Clerk CRP-XIV Recruitment (Nov 2025)",
            "organization": "Institute of Banking Personnel Selection (IBPS)",
            "advt_no": "CRP Clerks-XIV",
            "sector": "Banking",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Any Graduate",
            "vacancies": 6128,
            "vacancy_breakdown": {"UR": 2560, "OBC": 1620, "SC": 920, "ST": 460, "EWS": 568},
            "min_age": 20,
            "max_age": 28,
            "fee": {"general_obc_ews": 850, "sc_st_female": 175},
            "pay_scale": "₹24,050 - ₹64,480",
            "start_date": _offset_date(-75),
            "last_date": _offset_date(-50),
            "exam_date": _offset_date(-20),
            "selection_stages": ["Online Prelims", "Online Mains", "Local Language Test"],
            "highlights": ["Exam completed", "Results pending"],
            "official_url": "https://www.ibps.in",
            "is_new": False,
            "physical_required": False,
            "is_expired": True,
        },
        {
            "notification_id": "notif_sbi_clerk_oct2025_expired",
            "board_type": "latest_jobs",
            "title": "SBI Clerk Junior Associate Recruitment (Oct 2025)",
            "organization": "State Bank of India (SBI)",
            "advt_no": "SBI-CLERK-2025",
            "sector": "Banking",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Any Graduate",
            "vacancies": 8773,
            "vacancy_breakdown": {"UR": 3680, "OBC": 2310, "SC": 1310, "ST": 660, "EWS": 813},
            "min_age": 20,
            "max_age": 28,
            "fee": {"general_obc_ews": 750, "sc_st_female": 125},
            "pay_scale": "₹25,590 - ₹59,170",
            "start_date": _offset_date(-95),
            "last_date": _offset_date(-70),
            "exam_date": _offset_date(-35),
            "selection_stages": ["Online Prelims", "Online Mains", "LPT"],
            "highlights": ["Prelims completed", "Mains admit card released"],
            "official_url": "https://sbi.co.in/careers",
            "is_new": False,
            "physical_required": False,
            "is_expired": True,
        },
        {
            "notification_id": "notif_mpsc_psi_sept2025_expired",
            "board_type": "latest_jobs",
            "title": "MPSC Police Sub Inspector (PSI) Recruitment 2025",
            "organization": "Maharashtra Public Service Commission (MPSC)",
            "advt_no": "MPSC-PSI-042/2025",
            "sector": "State PSC",
            "state": "Maharashtra",
            "qualification_level": "bachelors",
            "qualification_label": "Any Bachelor's + Marathi Proficiency",
            "vacancies": 426,
            "vacancy_breakdown": {"UR": 165, "OBC": 100, "SC": 55, "ST": 30, "EWS": 42},
            "min_age": 19,
            "max_age": 38,
            "fee": {"general_obc_ews": 394, "sc_st_female": 294},
            "pay_scale": "₹38,600 - ₹1,22,800",
            "start_date": _offset_date(-110),
            "last_date": _offset_date(-85),
            "exam_date": _offset_date(-40),
            "selection_stages": ["Prelims", "Mains", "Physical & Medical", "Interview"],
            "highlights": ["Prelims result declared", "Mains on Jan 15"],
            "official_url": "https://mpsc.gov.in",
            "is_new": False,
            "physical_required": True,
            "is_expired": True,
        },
        {
            "notification_id": "notif_rrb_ntpc_aug2025_expired",
            "board_type": "latest_jobs",
            "title": "RRB NTPC Graduate Posts Recruitment (Aug 2025)",
            "organization": "Railway Recruitment Board (RRB)",
            "advt_no": "CEN 03/2025",
            "sector": "Railways",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Any Graduate",
            "vacancies": 7360,
            "vacancy_breakdown": {"UR": 3110, "OBC": 1950, "SC": 1100, "ST": 550, "EWS": 650},
            "min_age": 18,
            "max_age": 33,
            "fee": {"general_obc_ews": 500, "sc_st_female": 250},
            "pay_scale": "Pay Level 4 to 6 (₹25,500 - ₹1,12,400)",
            "start_date": _offset_date(-130),
            "last_date": _offset_date(-100),
            "exam_date": _offset_date(-55),
            "selection_stages": ["CBT-1", "CBT-2", "Skill Test", "DV"],
            "highlights": ["CBT-1 completed", "Scorecard released"],
            "official_url": "https://www.rrbcdg.gov.in",
            "is_new": False,
            "physical_required": False,
            "is_expired": True,
        },
        {
            "notification_id": "notif_upsc_cds_july2025_expired",
            "board_type": "latest_jobs",
            "title": "UPSC CDS (II) 2025 - Combined Defence Services Exam",
            "organization": "Union Public Service Commission (UPSC)",
            "advt_no": "CDS-(II)-2025",
            "sector": "Defence & CAPF",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Bachelor's Degree (For OTA) / 12th PCM (For IMA/INA/AFA)",
            "vacancies": 457,
            "vacancy_breakdown": {"IMA": 100, "INA": 32, "AFA": 35, "OTA": 290},
            "min_age": 19,
            "max_age": 24,
            "fee": {"general_obc_ews": 200, "sc_st_female": 0},
            "pay_scale": "Pay Level 10 (₹56,100 - ₹1,77,500)",
            "start_date": _offset_date(-145),
            "last_date": _offset_date(-120),
            "exam_date": _offset_date(-75),
            "selection_stages": ["Written Exam", "SSB Interview", "Medical Board"],
            "highlights": ["Exam completed", "Results expected mid-Jan"],
            "official_url": "https://www.upsc.gov.in",
            "is_new": False,
            "physical_required": True,
            "is_expired": True,
        },
        {
            "notification_id": "notif_ssc_je_june2025_expired",
            "board_type": "latest_jobs",
            "title": "SSC Junior Engineer (Civil / Electrical / Mechanical) 2025",
            "organization": "Staff Selection Commission (SSC)",
            "advt_no": "SSC-JE-2025",
            "sector": "Central Clerical & Inspector",
            "state": "All India",
            "qualification_level": "diploma",
            "qualification_label": "Diploma / B.E. / B.Tech in Engineering",
            "vacancies": 1627,
            "vacancy_breakdown": {"UR": 690, "OBC": 430, "SC": 245, "ST": 125, "EWS": 137},
            "min_age": 18,
            "max_age": 30,
            "fee": {"general_obc_ews": 100, "sc_st_female": 0},
            "pay_scale": "Pay Level 6 (₹35,400 - ₹1,12,400)",
            "start_date": _offset_date(-165),
            "last_date": _offset_date(-140),
            "exam_date": _offset_date(-95),
            "selection_stages": ["Paper-I (CBT)", "Paper-II (Descriptive)"],
            "highlights": ["Paper-I result declared", "Paper-II scheduled"],
            "official_url": "https://ssc.gov.in",
            "is_new": False,
            "physical_required": False,
            "is_expired": True,
        },
        {
            "notification_id": "notif_upsc_epfo_may2025_expired",
            "board_type": "latest_jobs",
            "title": "UPSC EPFO / APFC Recruitment Examination 2025",
            "organization": "Union Public Service Commission (UPSC)",
            "advt_no": "EPFO-2025",
            "sector": "Civil Services",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Bachelor's Degree (Preferably LLB / CA / CS / ICWA / MBA)",
            "vacancies": 421,
            "vacancy_breakdown": {"UR": 170, "OBC": 115, "SC": 65, "ST": 32, "EWS": 39},
            "min_age": 21,
            "max_age": 30,
            "fee": {"general_obc_ews": 200, "sc_st_female": 0},
            "pay_scale": "Pay Level 7 (₹44,900 - ₹1,42,400)",
            "start_date": _offset_date(-185),
            "last_date": _offset_date(-160),
            "exam_date": _offset_date(-110),
            "selection_stages": ["RT (Screening)", "Mains Exam", "Interview"],
            "highlights": ["RT completed", "Mains on Dec 22"],
            "official_url": "https://www.upsc.gov.in",
            "is_new": False,
            "physical_required": False,
            "is_expired": True,
        },
        {
            "notification_id": "notif_lic_ado_apr2025_expired",
            "board_type": "latest_jobs",
            "title": "LIC Apprentice Development Officer (ADO) Recruitment 2025",
            "organization": "Life Insurance Corporation of India (LIC)",
            "advt_no": "LIC-ADO-2025",
            "sector": "Banking",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Any Bachelor's Degree (21 years)",
            "vacancies": 8600,
            "vacancy_breakdown": {"UR": 3610, "OBC": 2260, "SC": 1290, "ST": 645, "EWS": 795},
            "min_age": 21,
            "max_age": 30,
            "fee": {"general_obc_ews": 700, "sc_st_female": 85},
            "pay_scale": "₹57,000/pm (During Training)",
            "start_date": _offset_date(-210),
            "last_date": _offset_date(-180),
            "exam_date": _offset_date(-130),
            "selection_stages": ["Prelims", "Mains", "Interview"],
            "highlights": ["Mains completed", "Interview calls expected"],
            "official_url": "https://licindia.in",
            "is_new": False,
            "physical_required": False,
            "is_expired": True,
        },
        {
            "notification_id": "notif_delhi_police_mar2025_expired",
            "board_type": "latest_jobs",
            "title": "Delhi Police Constable Executive Male/Female Recruitment 2025",
            "organization": "Delhi Police",
            "advt_no": "DP-CONST-2025",
            "sector": "Defence & CAPF",
            "state": "Delhi",
            "qualification_level": "intermediate",
            "qualification_label": "12th Pass (Class XII)",
            "vacancies": 7547,
            "vacancy_breakdown": {"UR": 3015, "OBC": 1890, "SC": 1135, "ST": 565, "EWS": 942},
            "min_age": 18,
            "max_age": 25,
            "fee": {"general_obc_ews": 100, "sc_st_female": 0},
            "pay_scale": "Pay Level 3 (₹21,700 - ₹69,100)",
            "start_date": _offset_date(-235),
            "last_date": _offset_date(-205),
            "exam_date": _offset_date(-155),
            "selection_stages": ["Computer Based Test", "PET / PST", "Medical"],
            "highlights": ["CBT completed", "PET schedule released"],
            "official_url": "https://delhipolice.gov.in",
            "is_new": False,
            "physical_required": True,
            "is_expired": True,
        },
        {
            "notification_id": "notif_ibps_po_feb2025_expired",
            "board_type": "latest_jobs",
            "title": "IBPS PO / Management Trainee CRP-XIV (Feb 2025)",
            "organization": "Institute of Banking Personnel Selection (IBPS)",
            "advt_no": "CRP PO/MT-XIV",
            "sector": "Banking",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Any Graduate (60% Marks)",
            "vacancies": 3955,
            "vacancy_breakdown": {"UR": 1660, "OBC": 1040, "SC": 590, "ST": 295, "EWS": 370},
            "min_age": 20,
            "max_age": 30,
            "fee": {"general_obc_ews": 850, "sc_st_female": 175},
            "pay_scale": "JMGS-I (₹48,480 + Allowances)",
            "start_date": _offset_date(-265),
            "last_date": _offset_date(-235),
            "exam_date": _offset_date(-185),
            "selection_stages": ["Prelims", "Mains", "Interview"],
            "highlights": ["All stages completed", "Final results declared"],
            "official_url": "https://www.ibps.in",
            "is_new": False,
            "physical_required": False,
            "is_expired": True,
        },
        {
            "notification_id": "notif_ssc_chsl_jan2025_expired",
            "board_type": "latest_jobs",
            "title": "SSC Combined Higher Secondary Level (CHSL) 2025",
            "organization": "Staff Selection Commission (SSC)",
            "advt_no": "SSC-CHSL-2025",
            "sector": "Central Clerical & Inspector",
            "state": "All India",
            "qualification_level": "intermediate",
            "qualification_label": "12th Pass (HSC)",
            "vacancies": 3712,
            "vacancy_breakdown": {"UR": 1575, "OBC": 980, "SC": 560, "ST": 280, "EWS": 317},
            "min_age": 18,
            "max_age": 27,
            "fee": {"general_obc_ews": 100, "sc_st_female": 0},
            "pay_scale": "Pay Level 2 to 4 (₹19,900 - ₹63,200)",
            "start_date": _offset_date(-290),
            "last_date": _offset_date(-260),
            "exam_date": _offset_date(-210),
            "selection_stages": ["Tier-I CBT", "Tier-II CBT", "Skill Test / Typing"],
            "highlights": ["Tier-I completed", "Tier-II admit card soon"],
            "official_url": "https://ssc.gov.in",
            "is_new": False,
            "physical_required": False,
            "is_expired": True,
        },
        {
            "notification_id": "notif_rrb_group_d_dec2024_expired",
            "board_type": "latest_jobs",
            "title": "RRB Group D Level 1 Posts Recruitment (Dec 2024)",
            "organization": "Railway Recruitment Board (RRB)",
            "advt_no": "CEN RRC-01/2024",
            "sector": "Railways",
            "state": "All India",
            "qualification_level": "high_school",
            "qualification_label": "10th Pass or ITI",
            "vacancies": 62907,
            "vacancy_breakdown": {"UR": 26620, "OBC": 16630, "SC": 9435, "ST": 4720, "EWS": 5502},
            "min_age": 18,
            "max_age": 33,
            "fee": {"general_obc_ews": 500, "sc_st_female": 250},
            "pay_scale": "Pay Level 1 (₹18,000 - ₹56,900)",
            "start_date": _offset_date(-320),
            "last_date": _offset_date(-285),
            "exam_date": _offset_date(-235),
            "selection_stages": ["CBT", "PET", "Document Verification", "Medical"],
            "highlights": ["CBT completed", "PET schedule region-wise"],
            "official_url": "https://www.rrbcdg.gov.in",
            "is_new": False,
            "physical_required": True,
            "is_expired": True,
        },
        {
            "notification_id": "notif_upsc_cisf_nov2024_expired",
            "board_type": "latest_jobs",
            "title": "UPSC CISF AC(EXE) LDCE-2024 Recruitment",
            "organization": "Union Public Service Commission (UPSC)",
            "advt_no": "CISF-AC-2024",
            "sector": "Defence & CAPF",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Bachelor's Degree",
            "vacancies": 487,
            "vacancy_breakdown": {"UR": 196, "OBC": 131, "SC": 73, "ST": 37, "EWS": 50},
            "min_age": 20,
            "max_age": 25,
            "fee": {"general_obc_ews": 200, "sc_st_female": 0},
            "pay_scale": "Pay Level 10 (₹56,100 - ₹1,77,500)",
            "start_date": _offset_date(-345),
            "last_date": _offset_date(-315),
            "exam_date": _offset_date(-260),
            "selection_stages": ["Written Exam", "PET / PST", "Medical", "Interview"],
            "highlights": ["All stages completed", "Merit list released"],
            "official_url": "https://www.upsc.gov.in",
            "is_new": False,
            "physical_required": True,
            "is_expired": True,
        },
        # --- ACTIVE ADMIT CARDS, RESULTS, ANSWER KEYS ---
        {
            "notification_id": "notif_upsc_capf_admit_2026",
            "board_type": "admit_card",
            "title": "UPSC CAPF (Assistant Commandant) Written Exam e-Admit Card Released",
            "organization": "Union Public Service Commission (UPSC)",
            "advt_no": "Exam Notice No. 08/2026-CPF",
            "sector": "Defence & CAPF",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Any Bachelor's Degree",
            "vacancies": 506,
            "vacancy_breakdown": {"UR": 204, "OBC": 136, "SC": 76, "ST": 39, "EWS": 51},
            "min_age": 20,
            "max_age": 25,
            "fee": {"general_obc_ews": 200, "sc_st_female": 0},
            "pay_scale": "Pay Level 10 (₹56,100 - ₹1,77,500)",
            "start_date": _offset_date(-60),
            "last_date": _offset_date(-30),
            "exam_date": _offset_date(10),
            "selection_stages": ["Paper I & II Written Exam", "PET / PST & Medical", "Interview"],
            "highlights": ["Download e-Admit Card with Registration ID / Roll No.", "Carry original Photo ID and black ballpoint pen"],
            "official_url": "https://upsconline.nic.in",
            "is_new": True,
            "physical_required": True,
        },
        {
            "notification_id": "notif_ssc_cgl_admit_2026",
            "board_type": "admit_card",
            "title": "SSC CGL Tier-II Exam City Intimation & Admit Card",
            "organization": "Staff Selection Commission (SSC)",
            "advt_no": "CGL-2026-TIER2",
            "sector": "Central Clerical & Inspector",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Bachelor's Degree",
            "vacancies": 17727,
            "vacancy_breakdown": {"UR": 7560, "OBC": 4520, "SC": 2610, "ST": 1310, "EWS": 1727},
            "min_age": 18,
            "max_age": 30,
            "fee": {"general_obc_ews": 100, "sc_st_female": 0},
            "pay_scale": "Pay Level 4 to 8 (₹25,500 - ₹1,51,100)",
            "start_date": _offset_date(-75),
            "last_date": _offset_date(-45),
            "exam_date": _offset_date(7),
            "selection_stages": ["Tier-I (Qualifying)", "Tier-II + Typing/DEST"],
            "highlights": ["Admit card available 4 days before exam date", "City intimation slip live on ssc.gov.in"],
            "official_url": "https://ssc.gov.in",
            "is_new": True,
            "physical_required": False,
        },
        {
            "notification_id": "notif_ibps_po_result_2026",
            "board_type": "result",
            "title": "IBPS PO / MT Mains Result & Interview Shortlist Declared",
            "organization": "Institute of Banking Personnel Selection (IBPS)",
            "advt_no": "CRP PO/MT-XV",
            "sector": "Banking",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Any Graduate",
            "vacancies": 4455,
            "vacancy_breakdown": {"UR": 1820, "OBC": 1190, "SC": 665, "ST": 335, "EWS": 445},
            "min_age": 20,
            "max_age": 30,
            "fee": {"general_obc_ews": 850, "sc_st_female": 175},
            "pay_scale": "JMGS-I (Basic ₹48,480 + Allowances)",
            "start_date": _offset_date(-110),
            "last_date": _offset_date(-80),
            "exam_date": _offset_date(-15),
            "selection_stages": ["Prelims", "Mains", "Interview (100 Marks)"],
            "highlights": ["Mains scorecard and section-wise cutoffs released", "Interview call letters follow in 10 days"],
            "official_url": "https://www.ibps.in",
            "is_new": True,
            "physical_required": False,
        },
        {
            "notification_id": "notif_rrb_alp_key_2026",
            "board_type": "answer_key",
            "title": "RRB Assistant Loco Pilot (ALP) CBT-1 Provisional Answer Key & Objection Link",
            "organization": "Railway Recruitment Board (RRB)",
            "advt_no": "CEN 01/2026",
            "sector": "Railways",
            "state": "All India",
            "qualification_level": "diploma",
            "qualification_label": "10th + ITI / Engineering Diploma",
            "vacancies": 18799,
            "vacancy_breakdown": {"UR": 7980, "OBC": 4950, "SC": 2810, "ST": 1410, "EWS": 1649},
            "min_age": 18,
            "max_age": 30,
            "fee": {"general_obc_ews": 500, "sc_st_female": 250},
            "pay_scale": "Pay Level 2 (₹19,900 + Running Allowance)",
            "start_date": _offset_date(-95),
            "last_date": _offset_date(-65),
            "exam_date": _offset_date(-8),
            "selection_stages": ["CBT-1", "CBT-2", "CBAT", "DV & Medical (A1)"],
            "highlights": ["Response sheet & provisional key active for objection raising", "₹50 per question objection fee (refunded if valid)"],
            "official_url": "https://www.rrbcdg.gov.in",
            "is_new": True,
            "physical_required": False,
        },
        {
            "notification_id": "notif_upsc_cse_upcoming_2027",
            "board_type": "upcoming",
            "title": "UPSC Civil Services (IAS / IPS / IFS) Prelims Upcoming Cycle",
            "organization": "Union Public Service Commission (UPSC)",
            "advt_no": "UPSC Annual Calendar",
            "sector": "Civil Services",
            "state": "All India",
            "qualification_level": "bachelors",
            "qualification_label": "Any Bachelor's Degree",
            "vacancies": 1050,
            "vacancy_breakdown": {"UR": 420, "OBC": 285, "SC": 158, "ST": 82, "EWS": 105},
            "min_age": 21,
            "max_age": 32,
            "fee": {"general_obc_ews": 100, "sc_st_female": 0},
            "pay_scale": "Pay Level 10 (₹56,100 - ₹1,77,500)",
            "start_date": _offset_date(20),
            "last_date": _offset_date(42),
            "exam_date": _offset_date(130),
            "selection_stages": ["Prelims (GS + CSAT)", "Mains", "Personality Test"],
            "highlights": ["OTR (One Time Registration) recommended in advance", "6 attempts (UR/EWS), 9 attempts (OBC), unlimited up to age limit (SC/ST)"],
            "official_url": "https://www.upsc.gov.in",
            "is_new": False,
            "physical_required": False,
        },
    ]


@router.get("/notifications")
async def list_job_notifications(
    board_type: Optional[str] = None,
    qualification: Optional[str] = None,
    state: Optional[str] = None,
    sector: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = "closing_soon",
    db: AsyncSession = Depends(get_db_session),
):
    """Return structured government job notifications with filtering, sorting, and uploaded PDFs."""
    feed = _build_notifications_feed()

    # Include extracted uploaded PDFs as active notifications
    try:
        res = await db.execute(
            select(Document, Extraction)
            .join(Extraction, Extraction.document_id == Document.id)
            .order_by(Document.created_at.desc())
        )
        for doc, ext in res.all():
            data = ext.extraction_data or {}
            age_info = data.get("age_limit") or {}
            vac_info = data.get("vacancies") or {}
            posts = data.get("posts") or []
            dates = data.get("important_dates") or []
            last_dt = dates[-1].get("date") if dates else _offset_date(30)
            start_dt = dates[0].get("date") if dates else date.today().isoformat()

            feed.insert(0, {
                "notification_id": doc.id,
                "board_type": "latest_jobs",
                "title": posts[0] if posts else doc.filename,
                "organization": data.get("organization") or "Uploaded Notification",
                "advt_no": data.get("advertisement_number") or doc.id,
                "sector": "Uploaded PDF",
                "state": "All India",
                "qualification_level": "bachelors",
                "qualification_label": (data.get("qualification") or {}).get("degree_level") or "As per PDF",
                "vacancies": int(vac_info.get("total") or 0),
                "vacancy_breakdown": {
                    k.upper(): v
                    for k, v in vac_info.items()
                    if k != "total" and isinstance(v, int)
                },
                "min_age": max(18, int(age_info.get("minimum_age") or 18)),
                "max_age": min(100, int(age_info.get("maximum_age") or 35)),
                "fee": data.get("fee") or {},
                "pay_scale": "See Extracted Notice",
                "start_date": start_dt,
                "last_date": last_dt,
                "exam_date": None,
                "selection_stages": (data.get("selection_process") or {}).get("stages") or [],
                "highlights": [f"Extracted from {doc.filename} ({doc.page_count} pages)"],
                "official_url": data.get("application_link") or data.get("official_website") or "",
                "is_new": True,
                "is_uploaded": True,
                "physical_required": False,
            })
    except Exception as e:
        logger.warning(f"Could not include uploaded PDFs in notifications feed: {e}")

    counts = {
        "all": len(feed),
        "latest_jobs": sum(1 for n in feed if n["board_type"] == "latest_jobs"),
        "admit_card": sum(1 for n in feed if n["board_type"] == "admit_card"),
        "result": sum(1 for n in feed if n["board_type"] == "result"),
        "answer_key": sum(1 for n in feed if n["board_type"] == "answer_key"),
        "upcoming": sum(1 for n in feed if n["board_type"] == "upcoming"),
    }

    q = (search or "").strip().lower()
    today = date.today()
    results = []
    for item in feed:
        if board_type and board_type != "all" and item["board_type"] != board_type:
            continue
        if qualification and qualification != "all" and item["qualification_level"] != qualification:
            continue
        if state and state != "All" and item["state"].lower() not in (state.lower(), "all india"):
            continue
        if sector and sector != "All" and item["sector"].lower() != sector.lower():
            continue
        if q and q not in item["title"].lower() and q not in item["organization"].lower() and q not in item["sector"].lower():
            continue

        days_left = None
        try:
            last_d = date.fromisoformat(str(item["last_date"])[:10])
            days_left = (last_d - today).days
        except ValueError:
            pass

        results.append({**item, "days_left": days_left})

    if sort_by == "vacancies":
        results.sort(key=lambda x: x.get("vacancies", 0), reverse=True)
    elif sort_by == "closing_soon":
        results.sort(key=lambda x: (x["days_left"] is None or x["days_left"] < 0, x["days_left"] if x["days_left"] is not None else 9999))
    elif sort_by == "newest":
        results.sort(key=lambda x: str(x.get("start_date") or ""), reverse=True)

    return {
        "total": len(results),
        "counts": counts,
        "sectors": sorted({n["sector"] for n in feed}),
        "states": sorted({n["state"] for n in feed}),
        "notifications": results,
    }


@router.get("/notifications/{notification_id}")
async def get_notification_detail(notification_id: str, db: AsyncSession = Depends(get_db_session)):
    """Fetch full dossier details for a single government job notification."""
    feed_res = await list_job_notifications(db=db)
    for item in feed_res["notifications"]:
        if item["notification_id"] == notification_id:
            return item
    raise HTTPException(status_code=404, detail=f"Notification '{notification_id}' not found")

