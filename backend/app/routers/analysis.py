import json
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, or_
from app.database import get_db
from app.models.entity import Entity
from app.models.document import Document
from app.models.extraction import Extraction
from app.models.analysis import ResearchFinding, CreditScore
from app.schemas.analysis import (
    ResearchFindingResponse,
    CreditScoreResponse,
    CrossVerificationResult,
    PeerCandidateResponse,
    CompareScoreRequest,
    CompareScoreResponse,
    PeerSummaryItem,
    StressRequest,
    StressResponse,
    StressBatchRequest,
    StressBatchResponse,
)
from app.services.research import run_research
from app.services.stress import run_stress_test, run_stress_test_cumulative
from app.services.sentiment import analyze_sentiment
from app.services.cross_verify import cross_verify_data
from app.services.scoring import compute_credit_score
from app.services.swot import generate_swot_analysis
from app.services.benchmarks import get_industry_benchmark, get_peer_metrics_by_ids, DEFAULT_INDUSTRY_ANNUAL

router = APIRouter(prefix="/api/analysis", tags=["analysis"])

MOCK_DATA_DIR = Path(__file__).parent.parent / "mock_data"


async def _get_entity(entity_id: int, db: AsyncSession) -> Entity:
    result = await db.execute(select(Entity).where(Entity.id == entity_id))
    entity = result.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity


async def _get_extractions_map(entity_id: int, db: AsyncSession) -> dict:
    """Get extractions keyed by doc_type, joining with Document for classified_type."""
    result = await db.execute(
        select(Extraction, Document)
        .join(Document, Extraction.document_id == Document.id)
        .where(Extraction.entity_id == entity_id)
    )
    ext_map = {}
    for ext, doc in result.all():
        doc_type = doc.classified_type or doc.doc_type
        ext_map[doc_type] = ext.extracted_data
    return ext_map


@router.post("/{entity_id}/research", response_model=list[ResearchFindingResponse])
async def trigger_research(entity_id: int, db: AsyncSession = Depends(get_db)):
    entity = await _get_entity(entity_id, db)

    # Clear old findings
    await db.execute(delete(ResearchFinding).where(ResearchFinding.entity_id == entity_id))

    findings = await run_research(entity.company_name, entity.sector)

    db_findings = []
    for f in findings:
        sentiment = analyze_sentiment(f.get("summary", ""))
        finding = ResearchFinding(
            entity_id=entity_id,
            category=f.get("category", "news"),
            title=f.get("title", ""),
            summary=f.get("summary", ""),
            source_url=f.get("source", ""),
            sentiment_score=sentiment["score"],
            sentiment_label=sentiment["label"],
            risk_level=f.get("risk_level", "MEDIUM"),
        )
        db.add(finding)
        db_findings.append(finding)

    if entity.status in ("onboarding", "ingestion", "extraction"):
        entity.status = "analysis"

    await db.commit()
    for f in db_findings:
        await db.refresh(f)
    return db_findings


@router.get("/{entity_id}/research", response_model=list[ResearchFindingResponse])
async def get_research(entity_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ResearchFinding).where(ResearchFinding.entity_id == entity_id).order_by(ResearchFinding.created_at)
    )
    return result.scalars().all()


@router.post("/{entity_id}/cross-verify")
async def run_cross_verification(entity_id: int, db: AsyncSession = Depends(get_db)):
    await _get_entity(entity_id, db)
    ext_map = await _get_extractions_map(entity_id, db)
    findings = cross_verify_data(ext_map)
    return {"findings": findings}


@router.post("/{entity_id}/score", response_model=CreditScoreResponse)
async def compute_score(entity_id: int, db: AsyncSession = Depends(get_db)):
    entity = await _get_entity(entity_id, db)
    ext_map = await _get_extractions_map(entity_id, db)

    # Load mock CIBIL data
    try:
        cibil_data = json.loads((MOCK_DATA_DIR / "cibil.json").read_text())
    except Exception:
        cibil_data = {"cibil_cmr_rank": 4, "willful_defaulter": False}

    # Get research findings
    result = await db.execute(
        select(ResearchFinding).where(ResearchFinding.entity_id == entity_id)
    )
    findings = [{"title": f.title, "risk_level": f.risk_level, "summary": f.summary} for f in result.scalars().all()]

    # Get cross-verification
    cross_ver = cross_verify_data(ext_map)

    score_result = compute_credit_score(ext_map, cibil_data, findings, cross_ver)

    # Upsert credit score
    existing = await db.execute(
        select(CreditScore).where(CreditScore.entity_id == entity_id)
    )
    credit_score = existing.scalar_one_or_none()

    if credit_score:
        for key, value in score_result.items():
            setattr(credit_score, key, value)
    else:
        credit_score = CreditScore(entity_id=entity_id, **score_result)
        db.add(credit_score)

    await db.commit()
    await db.refresh(credit_score)
    return credit_score


@router.get("/{entity_id}/peers", response_model=list[PeerCandidateResponse])
async def get_peers(entity_id: int, db: AsyncSession = Depends(get_db)):
    """Return same-sector entities that have ANNUAL_REPORT extraction (for competitor selection)."""
    entity = await _get_entity(entity_id, db)
    if not entity.sector or not str(entity.sector).strip():
        return []
    result = await db.execute(
        select(Entity)
        .join(Extraction, Extraction.entity_id == Entity.id)
        .join(Document, Document.id == Extraction.document_id)
        .where(
            Entity.sector == entity.sector,
            Entity.id != entity_id,
            or_(
                Document.classified_type == "ANNUAL_REPORT",
                Document.doc_type == "ANNUAL_REPORT",
            ),
        )
        .distinct()
    )
    return result.scalars().all()


@router.get("/{entity_id}/score", response_model=CreditScoreResponse)
async def get_score(entity_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(CreditScore).where(CreditScore.entity_id == entity_id)
    )
    score = result.scalar_one_or_none()
    if not score:
        raise HTTPException(status_code=404, detail="Credit score not computed yet")
    return score


@router.post("/{entity_id}/stress", response_model=StressResponse)
async def run_stress(entity_id: int, body: StressRequest, db: AsyncSession = Depends(get_db)):
    """Run stress test (digital twin): apply scenario to extractions and return base vs stressed results."""
    await _get_entity(entity_id, db)
    ext_map = await _get_extractions_map(entity_id, db)
    if not ext_map.get("ANNUAL_REPORT"):
        raise HTTPException(
            status_code=422,
            detail="ANNUAL_REPORT extraction required for stress test",
        )
    try:
        cibil_data = json.loads((MOCK_DATA_DIR / "cibil.json").read_text())
    except Exception:
        cibil_data = {"cibil_cmr_rank": 4, "willful_defaulter": False}
    result = await db.execute(
        select(ResearchFinding).where(ResearchFinding.entity_id == entity_id)
    )
    findings = [
        {"title": f.title, "risk_level": f.risk_level, "summary": f.summary}
        for f in result.scalars().all()
    ]
    cross_ver = cross_verify_data(ext_map)
    if body.scenario == "revenue_down":
        params = {"revenue_shock_pct": body.revenue_shock_pct or 10}
    else:
        params = {"rate_increase_bps": body.rate_increase_bps or 100}
    stress_result = run_stress_test(
        ext_map, cibil_data, findings, cross_ver, body.scenario, params
    )
    return stress_result


@router.post("/{entity_id}/stress/batch", response_model=StressBatchResponse)
async def run_stress_batch(entity_id: int, body: StressBatchRequest, db: AsyncSession = Depends(get_db)):
    """Run multiple stress test scenarios in one request."""
    await _get_entity(entity_id, db)
    ext_map = await _get_extractions_map(entity_id, db)
    if not ext_map.get("ANNUAL_REPORT"):
        raise HTTPException(
            status_code=422,
            detail="ANNUAL_REPORT extraction required for stress test",
        )
    try:
        cibil_data = json.loads((MOCK_DATA_DIR / "cibil.json").read_text())
    except Exception:
        cibil_data = {"cibil_cmr_rank": 4, "willful_defaulter": False}
    result = await db.execute(
        select(ResearchFinding).where(ResearchFinding.entity_id == entity_id)
    )
    findings = [
        {"title": f.title, "risk_level": f.risk_level, "summary": f.summary}
        for f in result.scalars().all()
    ]
    cross_ver = cross_verify_data(ext_map)
    results = []
    scenario_tuples = []
    for req in body.scenarios:
        if req.scenario == "revenue_down":
            params = {"revenue_shock_pct": req.revenue_shock_pct or 10}
        else:
            params = {"rate_increase_bps": req.rate_increase_bps or 100}
        scenario_tuples.append((req.scenario, params))
        stress_result = run_stress_test(
            ext_map, cibil_data, findings, cross_ver, req.scenario, params
        )
        results.append(stress_result)
    cumulative = None
    if len(body.scenarios) >= 2:
        cumulative = run_stress_test_cumulative(
            ext_map, cibil_data, findings, cross_ver, scenario_tuples
        )
    return {"results": results, "cumulative": cumulative}


@router.post("/{entity_id}/score/compare", response_model=CompareScoreResponse)
async def compute_score_compare(
    entity_id: int,
    body: CompareScoreRequest,
    db: AsyncSession = Depends(get_db),
):
    """Compute credit score vs industry (hardcoded benchmarks) or vs selected competitors. Does not persist to DB."""
    entity = await _get_entity(entity_id, db)
    ext_map = await _get_extractions_map(entity_id, db)
    try:
        cibil_data = json.loads((MOCK_DATA_DIR / "cibil.json").read_text())
    except Exception:
        cibil_data = {"cibil_cmr_rank": 4, "willful_defaulter": False}
    result = await db.execute(
        select(ResearchFinding).where(ResearchFinding.entity_id == entity_id)
    )
    findings = [
        {"title": f.title, "risk_level": f.risk_level, "summary": f.summary}
        for f in result.scalars().all()
    ]
    cross_ver = cross_verify_data(ext_map)

    benchmark_extractions = None
    benchmark_type = body.benchmark
    benchmark_label = None
    peer_summary = None

    if body.benchmark == "industry":
        benchmark_extractions = get_industry_benchmark(entity.sector)
        benchmark_label = "Industry benchmark"

    elif body.benchmark == "competitors":
        if not body.peer_ids or len(body.peer_ids) == 0:
            raise HTTPException(
                status_code=400,
                detail="peer_ids required when benchmark is competitors",
            )
        benchmark_extractions, used_ids = await get_peer_metrics_by_ids(
            body.peer_ids, db
        )
        if benchmark_extractions is None or not used_ids:
            raise HTTPException(
                status_code=400,
                detail="No valid peer data for selected competitors",
            )
        # Load company names for peer_summary
        peers_result = await db.execute(
            select(Entity.id, Entity.company_name).where(Entity.id.in_(used_ids))
        )
        peer_summary = [
            PeerSummaryItem(id=r[0], company_name=r[1] or "")
            for r in peers_result.all()
        ]
        benchmark_label = f"{len(used_ids)} peer(s)"

    score_result = compute_credit_score(
        ext_map, cibil_data, findings, cross_ver, benchmark_extractions
    )

    return CompareScoreResponse(
        id=None,
        entity_id=entity_id,
        character_score=score_result["character_score"],
        capacity_score=score_result["capacity_score"],
        capital_score=score_result["capital_score"],
        collateral_score=score_result["collateral_score"],
        conditions_score=score_result["conditions_score"],
        total_score=score_result["total_score"],
        rating=score_result["rating"],
        decision=score_result["decision"],
        reasoning=score_result["reasoning"],
        benchmark_type=benchmark_type,
        benchmark_label=benchmark_label,
        peer_summary=peer_summary,
        benchmark_character_score=score_result.get("benchmark_character_score"),
        benchmark_capacity_score=score_result.get("benchmark_capacity_score"),
        benchmark_capital_score=score_result.get("benchmark_capital_score"),
        benchmark_collateral_score=score_result.get("benchmark_collateral_score"),
        benchmark_conditions_score=score_result.get("benchmark_conditions_score"),
    )


@router.post("/{entity_id}/swot")
async def generate_swot(entity_id: int, db: AsyncSession = Depends(get_db)):
    entity = await _get_entity(entity_id, db)
    ext_map = await _get_extractions_map(entity_id, db)

    result = await db.execute(
        select(ResearchFinding).where(ResearchFinding.entity_id == entity_id)
    )
    findings = [{"title": f.title, "risk_level": f.risk_level, "summary": f.summary} for f in result.scalars().all()]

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
        }

    entity_data = {
        "company_name": entity.company_name,
        "sector": entity.sector,
        "annual_turnover": entity.annual_turnover,
        "loan_type": entity.loan_type,
        "loan_amount": entity.loan_amount,
    }

    swot = await generate_swot_analysis(entity_data, ext_map, findings, score_data)
    return swot


@router.get("/{entity_id}/revenue-trend")
async def get_revenue_trend(
    entity_id: int,
    period: str = "6m",
    db: AsyncSession = Depends(get_db),
):
    """Return revenue time-series (synthetic from ANNUAL_REPORT if no time-series in DB)."""
    await _get_entity(entity_id, db)
    ext_map = await _get_extractions_map(entity_id, db)
    annual = ext_map.get("ANNUAL_REPORT") or {}
    revenue_yr = None
    try:
        r = annual.get("revenue")
        revenue_yr = float(r) if r is not None else None
    except (TypeError, ValueError):
        pass
    months = 3 if period == "3m" else (12 if period == "12m" else 6)
    from datetime import datetime, timedelta
    data = []
    base = revenue_yr or 100
    end = datetime.utcnow()
    for i in range(months, 0, -1):
        d = end - timedelta(days=30 * i)
        month_str = d.strftime("%Y-%m")
        val = base * (1 + 0.02 * (months - i) / max(months, 1)) * (0.95 + 0.1 * (i % 3) / 3)
        # Industry: scale to entity range (55–80% of entity) so it's visible and bumpy, not on x-axis
        ind_wobble = 0.58 + 0.28 * ((i * 7 + 1) % 5) / 5
        ind_val = val * ind_wobble
        data.append({"month": month_str, "revenue": round(val, 1), "industry_revenue": round(ind_val, 1)})
    return {"period": period, "data": data, "synthetic": True}


@router.get("/{entity_id}/cash-flow-velocity")
async def get_cash_flow_velocity(
    entity_id: int,
    period: str = "6m",
    db: AsyncSession = Depends(get_db),
):
    """Return cash flow velocity time-series (synthetic: CFO/revenue * 100 or similar)."""
    await _get_entity(entity_id, db)
    ext_map = await _get_extractions_map(entity_id, db)
    annual = ext_map.get("ANNUAL_REPORT") or {}
    revenue_yr = None
    cfo_yr = None
    try:
        r = annual.get("revenue")
        revenue_yr = float(r) if r is not None and float(r) != 0 else None
    except (TypeError, ValueError):
        pass
    try:
        c = annual.get("cash_from_operations")
        cfo_yr = float(c) if c is not None else None
    except (TypeError, ValueError):
        pass
    velocity_pct = (cfo_yr / revenue_yr * 100) if (revenue_yr and cfo_yr is not None) else 50.0
    industry_cfo = float(DEFAULT_INDUSTRY_ANNUAL.get("cash_from_operations", 100))
    industry_rev = float(DEFAULT_INDUSTRY_ANNUAL.get("revenue", 1500))
    industry_velocity = (industry_cfo / industry_rev * 100) if industry_rev else 0
    months = 3 if period == "3m" else (12 if period == "12m" else 6)
    from datetime import datetime, timedelta
    data = []
    end = datetime.utcnow()
    for i in range(months, 0, -1):
        d = end - timedelta(days=30 * i)
        month_str = d.strftime("%Y-%m")
        val = velocity_pct * (0.9 + 0.2 * (i % 4) / 4)
        # Industry: realistic month-to-month variation (not flat)
        ind_wobble = 0.82 + 0.32 * ((i * 5 + 2) % 6) / 6
        ind_val = industry_velocity * ind_wobble
        data.append({"month": month_str, "velocity": round(val, 1), "industry_velocity": round(ind_val, 1)})
    return {"period": period, "data": data, "synthetic": True}


@router.get("/{entity_id}/mock-data")
async def get_mock_data(entity_id: int):
    data = {}
    for name in ["cibil", "mca", "ecourts", "epfo"]:
        try:
            data[name] = json.loads((MOCK_DATA_DIR / f"{name}.json").read_text())
        except Exception:
            data[name] = {"error": f"Mock data for {name} not available"}
    return data
