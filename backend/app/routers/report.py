import os
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.entity import Entity
from app.models.analysis import CreditScore, Report
from app.schemas.report import ReportResponse
from app.services.report_gen import generate_full_report
from app.services.docx_builder import build_credit_report_with_data
from app.models.document import Document
from app.models.extraction import Extraction
from app.config import settings

router = APIRouter(prefix="/api/report", tags=["report"])


@router.post("/{entity_id}/generate", response_model=ReportResponse)
async def generate_report(entity_id: int, db: AsyncSession = Depends(get_db)):
    # Verify entity
    result = await db.execute(select(Entity).where(Entity.id == entity_id))
    entity = result.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")

    # Check for existing report
    existing = await db.execute(select(Report).where(Report.entity_id == entity_id))
    report = existing.scalar_one_or_none()

    if not report:
        report = Report(entity_id=entity_id, sections={}, status="generating")
        db.add(report)
        await db.commit()
        await db.refresh(report)
    else:
        report.status = "generating"
        await db.commit()

    try:
        # Generate sections
        sections = await generate_full_report(entity_id, db)

        # Get score data
        score_result = await db.execute(
            select(CreditScore).where(CreditScore.entity_id == entity_id)
        )
        credit_score = score_result.scalar_one_or_none()
        score_data = {}
        if credit_score:
            score_data = {
                "total_score": credit_score.total_score,
                "rating": credit_score.rating,
                "decision": credit_score.decision,
                "character_score": credit_score.character_score,
                "capacity_score": credit_score.capacity_score,
                "capital_score": credit_score.capital_score,
                "collateral_score": credit_score.collateral_score,
                "conditions_score": credit_score.conditions_score,
            }

        # Build DOCX
        entity_data = {
            "company_name": entity.company_name,
            "cin": entity.cin,
            "pan": entity.pan,
            "sector": entity.sector,
            "annual_turnover": entity.annual_turnover,
            "loan_type": entity.loan_type,
            "loan_amount": entity.loan_amount,
            "loan_tenure_months": entity.loan_tenure_months,
            "interest_rate": entity.interest_rate,
        }

        # Gather extraction data for charts
        ext_result = await db.execute(
            select(Extraction, Document)
            .join(Document, Extraction.document_id == Document.id)
            .where(Extraction.entity_id == entity_id)
        )
        extractions_map = {}
        for ext, doc in ext_result.all():
            doc_type = doc.classified_type or doc.doc_type
            extractions_map[doc_type] = ext.extracted_data

        output_path = os.path.join(
            settings.UPLOAD_DIR, str(entity_id), f"credit_report_{entity_id}.docx"
        )
        build_credit_report_with_data(entity_data, sections, score_data, extractions_map, output_path)

        # Update report
        report.sections = sections
        report.file_path = output_path
        report.status = "completed"

        # Update entity status
        entity.status = "completed"

        await db.commit()
        await db.refresh(report)
        return report

    except Exception as e:
        report.status = "failed"
        report.sections = {"error": str(e)}
        await db.commit()
        await db.refresh(report)
        raise HTTPException(
            status_code=500, detail=f"Report generation failed: {str(e)}"
        )


@router.get("/{entity_id}/preview")
async def preview_report(entity_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Report).where(Report.entity_id == entity_id))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not generated yet")

    entity_result = await db.execute(select(Entity).where(Entity.id == entity_id))
    entity = entity_result.scalar_one_or_none()

    score_result = await db.execute(
        select(CreditScore).where(CreditScore.entity_id == entity_id)
    )
    credit_score = score_result.scalar_one_or_none()
    score_data = None
    if credit_score:
        score_data = {
            "total_score": credit_score.total_score,
            "rating": credit_score.rating,
            "decision": credit_score.decision,
        }

    return {
        "entity_name": entity.company_name if entity else "Unknown",
        "sections": report.sections,
        "score": score_data,
        "generated_at": report.created_at.isoformat()
        if report.created_at
        else datetime.now().isoformat(),
    }


@router.get("/{entity_id}/download")
async def download_report(entity_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Report).where(Report.entity_id == entity_id))
    report = result.scalar_one_or_none()
    if not report or not report.file_path:
        raise HTTPException(status_code=404, detail="Report not generated yet")

    if not os.path.exists(report.file_path):
        raise HTTPException(status_code=404, detail="Report file not found")

    entity_result = await db.execute(select(Entity).where(Entity.id == entity_id))
    entity = entity_result.scalar_one_or_none()
    filename = f"Credit_Report_{entity.company_name.replace(' ', '_') if entity else entity_id}.docx"

    return FileResponse(
        report.file_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=filename,
    )
