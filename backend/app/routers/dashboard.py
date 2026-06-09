from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.entity import Entity
from app.models.analysis import Report
from app.models.document import Document
from app.models.extraction import Extraction
from app.schemas.dashboard import (
    DashboardEntityResponse,
    CreditScoreSummary,
    ExtractionHighlights,
)

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/entities", response_model=list[DashboardEntityResponse])
async def get_dashboard_entities(db: AsyncSession = Depends(get_db)):
    """Return all entities with credit_score, report_snippet, and extraction_highlights for dashboard cards."""
    # Load entities with credit_score in one query
    result = await db.execute(
        select(Entity)
        .options(selectinload(Entity.credit_score))
        .order_by(Entity.created_at.desc())
    )
    entities = result.scalars().unique().all()

    if not entities:
        return []

    entity_ids = [e.id for e in entities]

    # Load reports (completed only) for report_snippet
    report_result = await db.execute(
        select(Report).where(
            Report.entity_id.in_(entity_ids),
            Report.status == "completed",
            Report.sections.isnot(None),
        )
    )
    reports = report_result.scalars().all()
    report_snippets = {}
    for r in reports:
        if r.entity_id not in report_snippets and r.sections:
            raw = r.sections.get("executive_summary") if isinstance(r.sections, dict) else None
            if raw:
                report_snippets[r.entity_id] = (str(raw))[:150]

    # Load ANNUAL_REPORT extraction per entity (Extraction join Document)
    ext_result = await db.execute(
        select(Extraction)
        .join(Document, Extraction.document_id == Document.id)
        .where(
            Extraction.entity_id.in_(entity_ids),
            or_(Document.classified_type == "ANNUAL_REPORT", Document.doc_type == "ANNUAL_REPORT"),
        )
    )
    extractions = ext_result.scalars().all()
    extraction_by_entity = {}
    for ext in extractions:
        if ext.entity_id not in extraction_by_entity and ext.extracted_data:
            data = ext.extracted_data
            extraction_by_entity[ext.entity_id] = ExtractionHighlights(
                revenue=_num(data, "revenue"),
                ebitda=_num(data, "ebitda"),
                net_worth=_num(data, "net_worth"),
                total_debt=_num(data, "total_debt"),
            )

    # Build response list
    out = []
    for e in entities:
        cs = None
        if e.credit_score:
            cs = CreditScoreSummary(
                total_score=e.credit_score.total_score,
                rating=e.credit_score.rating,
                decision=e.credit_score.decision,
                character_score=e.credit_score.character_score,
                capacity_score=e.credit_score.capacity_score,
                capital_score=e.credit_score.capital_score,
                collateral_score=e.credit_score.collateral_score,
                conditions_score=e.credit_score.conditions_score,
            )
        out.append(
            DashboardEntityResponse(
                id=e.id,
                company_name=e.company_name,
                cin=e.cin,
                pan=e.pan,
                sector=e.sector,
                incorporation_date=e.incorporation_date,
                annual_turnover=e.annual_turnover,
                loan_type=e.loan_type,
                loan_amount=e.loan_amount,
                loan_tenure_months=e.loan_tenure_months,
                interest_rate=e.interest_rate,
                status=e.status,
                created_at=e.created_at,
                updated_at=e.updated_at,
                credit_score=cs,
                report_snippet=report_snippets.get(e.id),
                extraction_highlights=extraction_by_entity.get(e.id),
            )
        )
    return out


def _num(data: dict, key: str):
    if not data or key not in data:
        return None
    try:
        return float(data[key])
    except (TypeError, ValueError):
        return None
