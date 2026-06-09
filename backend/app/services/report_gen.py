import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.entity import Entity
from app.models.extraction import Extraction
from app.models.analysis import ResearchFinding, CreditScore, Report
from app.services.gemini_service import generate_report_section

REPORT_SECTIONS = [
    "executive_summary",
    "company_overview",
    "financial_analysis",
    "borrowing_profile",
    "shareholding_analysis",
    "asset_liability_management",
    "portfolio_quality",
    "credit_score_assessment",
    "cross_verification_findings",
    "research_findings",
    "swot_analysis",
    "recommendation",
]


async def generate_full_report(entity_id: int, db: AsyncSession) -> dict:
    """Generate complete credit assessment report."""

    # Gather entity data
    result = await db.execute(select(Entity).where(Entity.id == entity_id))
    entity = result.scalar_one_or_none()
    if not entity:
        raise ValueError("Entity not found")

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

    # Gather extractions
    ext_result = await db.execute(select(Extraction).where(Extraction.entity_id == entity_id))
    extractions = {ext.schema_name: ext.extracted_data for ext in ext_result.scalars().all()}

    # Gather research
    res_result = await db.execute(select(ResearchFinding).where(ResearchFinding.entity_id == entity_id))
    research = [
        {
            "title": r.title,
            "summary": r.summary,
            "risk_level": r.risk_level,
            "category": r.category,
        }
        for r in res_result.scalars().all()
    ]

    # Gather credit score
    score_result = await db.execute(select(CreditScore).where(CreditScore.entity_id == entity_id))
    credit_score = score_result.scalar_one_or_none()
    score_data = {}
    if credit_score:
        score_data = {
            "character_score": credit_score.character_score,
            "capacity_score": credit_score.capacity_score,
            "capital_score": credit_score.capital_score,
            "collateral_score": credit_score.collateral_score,
            "conditions_score": credit_score.conditions_score,
            "total_score": credit_score.total_score,
            "rating": credit_score.rating,
            "decision": credit_score.decision,
            "reasoning": credit_score.reasoning,
        }

    # Generate each section
    sections = {}
    for section_name in REPORT_SECTIONS:
        section_data = {
            "entity": entity_data,
            "extractions": extractions,
            "research": research,
            "credit_score": score_data,
            "section_context": section_name,
        }
        try:
            content = await generate_report_section(
                section_name.replace("_", " ").title(), section_data
            )
            sections[section_name] = content
        except Exception as e:
            sections[section_name] = f"Error generating section: {str(e)}"

    return sections
