"""
BharatGov AI - Exam Prep MCQ Quiz Routes

Provides GK/GS/Polity/Aptitude practice MCQs (inspired by GovFitAI)
plus optional AI-generated comprehension questions from an uploaded notice.
"""

import random
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import DocumentChunk, get_db_session
from app.core.extraction.llm_client import LLMClient

router = APIRouter()


_QUESTION_BANK: List[Dict[str, Any]] = [
    {
        "id": "pol_1",
        "category": "Indian Polity",
        "difficulty": "Medium",
        "question": "Which Article of the Indian Constitution deals with the Union Public Service Commission (UPSC) and State Public Service Commissions?",
        "options": ["Article 312", "Article 315", "Article 324", "Article 352"],
        "correct_index": 1,
        "explanation": "Article 315 provides for Public Service Commissions for the Union and for the States.",
    },
    {
        "id": "pol_2",
        "category": "Indian Polity",
        "difficulty": "Easy",
        "question": "Which Constitutional Amendment introduced the 10% Economically Weaker Sections (EWS) reservation in India?",
        "options": ["101st Amendment", "102nd Amendment", "103rd Amendment", "104th Amendment"],
        "correct_index": 2,
        "explanation": "The 103rd Constitutional Amendment Act, 2019 inserted Articles 15(6) and 16(6) for 10% EWS reservation.",
    },
    {
        "id": "pol_3",
        "category": "Indian Polity",
        "difficulty": "Medium",
        "question": "Equal opportunity in matters of public employment is guaranteed under which Fundamental Right Article?",
        "options": ["Article 14", "Article 15", "Article 16", "Article 19"],
        "correct_index": 2,
        "explanation": "Article 16 guarantees equality of opportunity for all citizens in matters relating to employment or appointment to any office under the State.",
    },
    {
        "id": "gk_1",
        "category": "General Knowledge",
        "difficulty": "Easy",
        "question": "Under which Union Ministry does the Sashastra Seema Bal (SSB) operate?",
        "options": ["Ministry of Defence", "Ministry of Home Affairs", "Ministry of External Affairs", "Ministry of Personnel"],
        "correct_index": 1,
        "explanation": "SSB is one of the Central Armed Police Forces (CAPFs) under the administrative control of the Ministry of Home Affairs (MHA).",
    },
    {
        "id": "gk_2",
        "category": "General Knowledge",
        "difficulty": "Medium",
        "question": "Which institution conducts the Combined Graduate Level (CGL) and Multi-Tasking Staff (MTS) examinations?",
        "options": ["UPSC", "NTA", "Staff Selection Commission (SSC)", "IBPS"],
        "correct_index": 2,
        "explanation": "The Staff Selection Commission (SSC) recruits for Group B (Non-Gazetted) and Group C posts across central ministries.",
    },
    {
        "id": "gk_3",
        "category": "General Knowledge",
        "difficulty": "Medium",
        "question": "What is the minimum qualifying age for appearing in the UPSC Civil Services Examination?",
        "options": ["18 years", "20 years", "21 years", "22 years"],
        "correct_index": 2,
        "explanation": "A candidate must have attained the age of 21 years as on the cutoff date to appear for UPSC CSE.",
    },
    {
        "id": "eco_1",
        "category": "Economy & Banking",
        "difficulty": "Easy",
        "question": "Which body acts as the lender of last resort for scheduled commercial banks in India?",
        "options": ["SEBI", "NABARD", "Reserve Bank of India (RBI)", "State Bank of India"],
        "correct_index": 2,
        "explanation": "The Reserve Bank of India (RBI) serves as the central bank and lender of last resort to commercial banks.",
    },
    {
        "id": "eco_2",
        "category": "Economy & Banking",
        "difficulty": "Medium",
        "question": "In Indian government pay matrices, which Pay Commission structure is currently in effect?",
        "options": ["5th CPC", "6th CPC", "7th CPC", "8th CPC"],
        "correct_index": 2,
        "explanation": "The 7th Central Pay Commission (CPC) Pay Matrix (Levels 1 to 18) governs central civil pay scales.",
    },
    {
        "id": "apt_1",
        "category": "Quantitative Aptitude",
        "difficulty": "Easy",
        "question": "In a recruitment of 500 posts, if 27% are reserved for OBC and 15% for SC, how many posts remain for other categories?",
        "options": ["210", "290", "310", "260"],
        "correct_index": 1,
        "explanation": "27% + 15% = 42% reserved, leaving 58% of 500 = 290 posts.",
    },
    {
        "id": "apt_2",
        "category": "Quantitative Aptitude",
        "difficulty": "Medium",
        "question": "A candidate runs 5 km in 20 minutes. What is their average speed in km/h?",
        "options": ["12 km/h", "15 km/h", "18 km/h", "20 km/h"],
        "correct_index": 1,
        "explanation": "20 minutes = 1/3 hour. Speed = 5 / (1/3) = 15 km/h.",
    },
    {
        "id": "ca_1",
        "category": "Current Affairs & Governance",
        "difficulty": "Medium",
        "question": "The National Recruitment Agency (NRA) was approved to conduct which common screening test for Group B and C non-gazetted posts?",
        "options": ["Common Eligibility Test (CET)", "National Aptitude Test (NAT)", "Unified Civil Test (UCT)", "Central Screening Exam (CSE)"],
        "correct_index": 0,
        "explanation": "NRA was set up to conduct the Common Eligibility Test (CET) for SSC, RRB, and IBPS preliminary screening.",
    },
    {
        "id": "ca_2",
        "category": "Current Affairs & Governance",
        "difficulty": "Easy",
        "question": "Under the Rights of Persons with Disabilities Act, 2016, what is the minimum disability percentage required to qualify as a Benchmark Disability (PwBD)?",
        "options": ["25%", "33%", "40%", "50%"],
        "correct_index": 2,
        "explanation": "RPwD Act 2016 defines 'person with benchmark disability' as a person with not less than 40% of a specified disability.",
    },
]


@router.get("/questions")
async def get_quiz_questions(
    category: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=20),
):
    """Return curated MCQ practice questions filtered by category."""
    pool = [
        q for q in _QUESTION_BANK
        if not category or category == "All" or q["category"].lower() == category.lower()
    ]
    random.shuffle(pool)
    categories = sorted({q["category"] for q in _QUESTION_BANK})
    return {
        "total": len(pool[:limit]),
        "categories": categories,
        "questions": pool[:limit],
    }


@router.post("/generate-from-document/{document_id}")
async def generate_document_quiz(
    document_id: str,
    count: int = Query(5, ge=1, le=10),
    db: AsyncSession = Depends(get_db_session),
):
    """Generate MCQ comprehension questions from an uploaded recruitment PDF."""
    res = await db.execute(
        select(DocumentChunk)
        .where(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.chunk_index.asc())
    )
    chunks = res.scalars().all()
    text = "\n".join(c.content for c in chunks if c.content)[:6000]
    if not text.strip():
        raise HTTPException(
            status_code=404,
            detail="No text chunks found for this document. Run data extraction first.",
        )

    prompt = (
        f"Create {count} multiple-choice questions to test a candidate's understanding "
        "of the key rules, dates, vacancies, fees, and eligibility in this recruitment notice.\n"
        "Output ONLY valid JSON in this exact format:\n"
        '{"questions": [{"question": "...", "options": ["A", "B", "C", "D"], '
        '"correct_index": 0, "explanation": "..."}]}\n\n'
        f"Notice text:\n{text}"
    )

    try:
        client = LLMClient()
        data = client.extract_json(prompt=prompt, temperature=0.2, max_retries=2)
        raw_qs = (data or {}).get("questions") or []
        formatted = []
        for idx, q in enumerate(raw_qs):
            opts = q.get("options") or []
            if len(opts) >= 2 and q.get("question"):
                formatted.append({
                    "id": f"{document_id}_q{idx}",
                    "category": "Uploaded Notice",
                    "difficulty": "Notice-Based",
                    "question": str(q["question"]),
                    "options": [str(o) for o in opts[:4]],
                    "correct_index": int(q.get("correct_index", 0)),
                    "explanation": str(q.get("explanation") or "Verified from uploaded notice."),
                })
        if formatted:
            return {"source": "document", "total": len(formatted), "questions": formatted}
    except Exception as e:
        logger.warning(f"Document quiz generation failed: {e}")

    raise HTTPException(
        status_code=500,
        detail="Could not generate quiz questions from this document right now.",
    )
