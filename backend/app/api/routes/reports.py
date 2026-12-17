"""
BharatGov AI - Report & Calendar Export Routes

Exposes downloadable eligibility reports (HTML/Markdown/JSON) and .ics deadline calendars.
"""

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict

from fastapi import APIRouter, Body, Depends, HTTPException
from fastapi.responses import PlainTextResponse, Response
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Document, Extraction, get_db_session
from app.core.eligibility import CandidateProfile, EligibilityChecker
from app.core.reports.generator import ReportConfig, ReportFormat, ReportGenerator
from app.api.routes.eligibility import _build_rules_from_extraction

router = APIRouter()
_checker = EligibilityChecker()


@router.post("/eligibility")
async def export_eligibility_report(
    payload: Dict[str, Any] = Body(...),
    db: AsyncSession = Depends(get_db_session),
):
    """Generate and return a downloadable HTML, Markdown, or JSON eligibility report."""
    fmt_raw = str(payload.get("format", "html")).lower()
    if fmt_raw not in ("html", "markdown", "json"):
        raise HTTPException(status_code=400, detail="Supported formats: html, markdown, json")

    try:
        profile = CandidateProfile(**payload.get("profile_data", {}))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid candidate profile: {e}")

    document_id = payload.get("document_id")
    if document_id:
        res = await db.execute(
            select(Extraction)
            .where(Extraction.document_id == document_id)
            .order_by(Extraction.id.desc())
        )
        ext = res.scalar_one_or_none()
        if not ext:
            raise HTTPException(status_code=404, detail=f"No extraction found for {document_id}")
        rules = _build_rules_from_extraction(ext.extraction_data)
    else:
        from app.core.eligibility import AgeRule, EligibilityRules, QualificationRule
        from app.core.eligibility.profile import EducationLevel

        rules = EligibilityRules(
            job_title=payload.get("job_title") or "Government Recruitment",
            age_rule=AgeRule(
                min_age=int(payload.get("min_age", 18)),
                max_age=int(payload.get("max_age", 32)),
                relaxations=AgeRule.get_standard_relaxations(),
            ),
            qualification_rule=QualificationRule(
                required_level=EducationLevel(payload.get("required_level", "bachelors")),
                required_fields=[],
                allow_higher=True,
            ),
        )

    result = _checker.check_eligibility(profile, rules)
    fmt = ReportFormat(fmt_raw)
    gen = ReportGenerator(ReportConfig(format=fmt, output_dir="./data/temp"))
    filepath = Path(gen.generate_eligibility_report(profile, result))
    content = filepath.read_text(encoding="utf-8")

    try:
        filepath.unlink(missing_ok=True)
    except OSError:
        pass

    media_types = {
        "html": "text/html",
        "markdown": "text/markdown",
        "json": "application/json",
    }
    ext_map = {"html": "html", "markdown": "md", "json": "json"}
    return Response(
        content=content,
        media_type=media_types[fmt_raw],
        headers={
            "Content-Disposition": f'attachment; filename="eligibility_report.{ext_map[fmt_raw]}"'
        },
    )


def _parse_event_date(raw: str) -> Optional[date]:
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(raw.strip(), fmt).date()
        except ValueError:
            continue
    return None


@router.get("/calendar/{document_id}")
async def download_document_calendar(
    document_id: str,
    db: AsyncSession = Depends(get_db_session),
):
    """Export an .ics calendar containing important dates from an extracted notice."""
    res = await db.execute(
        select(Document, Extraction)
        .join(Extraction, Extraction.document_id == Document.id)
        .where(Document.id == document_id)
        .order_by(Extraction.id.desc())
    )
    row = res.first()
    if not row:
        raise HTTPException(
            status_code=404,
            detail=f"Extracted recruitment data not found for document {document_id}",
        )

    doc, ext = row
    data = ext.extraction_data or {}
    org = data.get("organization") or doc.filename
    dates = data.get("important_dates") or []

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//BharatGov AI//Recruitment Calendar//EN",
        "CALSCALE:GREGORIAN",
        f"X-WR-CALNAME:{org}",
    ]

    added = 0
    for idx, item in enumerate(dates):
        dt = _parse_event_date(str(item.get("date", "")))
        if not dt:
            continue
        added += 1
        summary = f"{org}: {item.get('event', 'Important Date')}"
        dt_str = dt.strftime("%Y%m%d")
        dt_end = (dt + timedelta(days=1)).strftime("%Y%m%d")
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{document_id}-{idx}@bharatgov.ai",
            f"DTSTART;VALUE=DATE:{dt_str}",
            f"DTEND;VALUE=DATE:{dt_end}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:From {doc.filename} ({data.get('advertisement_number') or 'Official Notice'})",
            "END:VEVENT",
        ])

    if added == 0:
        tomorrow = date.today() + timedelta(days=1)
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{document_id}-reminder@bharatgov.ai",
            f"DTSTART;VALUE=DATE:{tomorrow.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{(tomorrow + timedelta(days=1)).strftime('%Y%m%d')}",
            f"SUMMARY:Review Official Dates for {org}",
            f"DESCRIPTION:Check {doc.filename} for exact deadlines.",
            "END:VEVENT",
        ])

    lines.append("END:VCALENDAR")
    ics_text = "\r\n".join(lines) + "\r\n"

    return PlainTextResponse(
        content=ics_text,
        media_type="text/calendar",
        headers={
            "Content-Disposition": f'attachment; filename="{document_id}_deadlines.ics"'
        },
    )


@router.get("/notification-calendar/{notification_id}")
async def download_notification_calendar(
    notification_id: str,
    db: AsyncSession = Depends(get_db_session),
):
    """Export an .ics deadline reminder calendar for any job notification in the board."""
    from app.api.routes.jobs import get_notification_detail

    item = await get_notification_detail(notification_id, db=db)
    title = item["title"]
    org = item["organization"]

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//BharatGov AI//Notification Calendar//EN",
        "CALSCALE:GREGORIAN",
        f"X-WR-CALNAME:{org}",
    ]

    date_pairs = [
        ("Application Opens", item.get("start_date")),
        ("Last Date to Apply", item.get("last_date")),
        ("Tentative Exam Date", item.get("exam_date")),
    ]

    added = 0
    for idx, (label, raw_dt) in enumerate(date_pairs):
        if not raw_dt:
            continue
        dt = _parse_event_date(str(raw_dt)[:10])
        if not dt:
            continue
        added += 1
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{notification_id}-{idx}@bharatgov.ai",
            f"DTSTART;VALUE=DATE:{dt.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{(dt + timedelta(days=1)).strftime('%Y%m%d')}",
            f"SUMMARY:{label}: {title}",
            f"DESCRIPTION:{org} ({item.get('advt_no') or ''}) - {item.get('official_url') or ''}",
            "END:VEVENT",
        ])

    if added == 0:
        tomorrow = date.today() + timedelta(days=1)
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{notification_id}-reminder@bharatgov.ai",
            f"DTSTART;VALUE=DATE:{tomorrow.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{(tomorrow + timedelta(days=1)).strftime('%Y%m%d')}",
            f"SUMMARY:Check Update: {title}",
            f"DESCRIPTION:{org} - {item.get('official_url') or ''}",
            "END:VEVENT",
        ])

    lines.append("END:VCALENDAR")
    return PlainTextResponse(
        content="\r\n".join(lines) + "\r\n",
        media_type="text/calendar",
        headers={
            "Content-Disposition": f'attachment; filename="{notification_id}_calendar.ics"'
        },
    )
