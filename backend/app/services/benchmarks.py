"""Sector and peer benchmark aggregation for credit score comparison."""
from typing import Any, Optional
import statistics
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from app.models.entity import Entity
from app.models.document import Document
from app.models.extraction import Extraction

# Hardcoded industry benchmarks (thresholds for "vs Industry" comparison).
# Same shape as ANNUAL_REPORT extraction: typical industry median-like values.
# Used when benchmark=industry; no DB lookup, no 409.
DEFAULT_INDUSTRY_ANNUAL = {
    "interest_coverage_ratio": 2.5,
    "ebitda_margin": 12.0,
    "debt_equity_ratio": 1.2,
    "net_worth": 500.0,
    "roe": 10.0,
    "total_assets": 2000.0,
    "total_debt": 800.0,
    "current_ratio": 1.5,
    "contingent_liabilities": 50.0,
    "cash_from_operations": 100.0,
    "revenue": 1500.0,
}
DEFAULT_INDUSTRY_SHAREHOLDING = {"promoter_pledge_pct": 15.0}


def get_industry_benchmark(sector: Optional[str]) -> dict[str, dict[str, Any]]:
    """
    Return hardcoded industry benchmark for scoring comparison (vs Industry).
    sector is ignored for now; one default set is used for all sectors.
    Returns {"ANNUAL_REPORT": {...}, "SHAREHOLDING": {...}}.
    """
    return {
        "ANNUAL_REPORT": dict(DEFAULT_INDUSTRY_ANNUAL),
        "SHAREHOLDING": dict(DEFAULT_INDUSTRY_SHAREHOLDING),
    }


# Metric keys used for benchmark-relative scoring (ANNUAL_REPORT and SHAREHOLDING)
ANNUAL_METRICS = [
    "interest_coverage_ratio",
    "ebitda_margin",
    "debt_equity_ratio",
    "net_worth",
    "roe",
    "total_assets",
    "total_debt",
    "current_ratio",
    "contingent_liabilities",
    "cash_from_operations",
    "revenue",
]
SHAREHOLDING_METRICS = ["promoter_pledge_pct"]


def _safe_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


async def get_extractions_map_for_entity(entity_id: int, db: AsyncSession) -> dict:
    """Get extractions keyed by doc_type (classified_type or doc_type from Document)."""
    result = await db.execute(
        select(Extraction, Document)
        .join(Document, Extraction.document_id == Document.id)
        .where(Extraction.entity_id == entity_id)
    )
    ext_map = {}
    for ext, doc in result.all():
        doc_type = doc.classified_type or doc.doc_type
        ext_map[doc_type] = ext.extracted_data or {}
    return ext_map


def _collect_numeric_values(ext_map: dict, doc_type: str, keys: list[str]) -> dict[str, list[float]]:
    """Collect numeric values for given keys from ext_map[doc_type]. Returns {key: [values]}."""
    data = ext_map.get(doc_type) or {}
    out = {k: [] for k in keys}
    for k in keys:
        v = _safe_float(data.get(k))
        if v is not None:
            out[k].append(v)
    return out


def _median_aggregate(all_values: dict[str, list[float]]) -> dict[str, float]:
    """For each key, compute median of list; return only keys with at least one value."""
    result = {}
    for k, values in all_values.items():
        if values:
            result[k] = statistics.median(values)
    return result


async def get_sector_median_metrics(
    sector: Optional[str],
    exclude_entity_id: int,
    db: AsyncSession,
) -> Optional[dict[str, dict[str, Any]]]:
    """
    Get median metrics for all entities in the same sector (excluding one entity).
    Returns {"ANNUAL_REPORT": {...}, "SHAREHOLDING": {...}} or None if no other entities with data.
    """
    if not sector or not sector.strip():
        return None

    # Entity IDs in same sector, excluding current
    entities_result = await db.execute(
        select(Entity.id).where(Entity.sector == sector, Entity.id != exclude_entity_id)
    )
    candidate_ids = [r[0] for r in entities_result.all()]
    if not candidate_ids:
        return None

    # Only entities that have ANNUAL_REPORT extraction (same join as dashboard)
    ext_result = await db.execute(
        select(Extraction.entity_id, Extraction.extracted_data)
        .join(Document, Extraction.document_id == Document.id)
        .where(
            Extraction.entity_id.in_(candidate_ids),
            or_(
                Document.classified_type == "ANNUAL_REPORT",
                Document.doc_type == "ANNUAL_REPORT",
            ),
        )
    )
    # One row per entity (take first extraction per entity for ANNUAL_REPORT)
    entity_annual = {}
    for entity_id, extracted_data in ext_result.all():
        if entity_id not in entity_annual and extracted_data:
            entity_annual[entity_id] = extracted_data

    if not entity_annual:
        return None

    # Collect values per metric across entities
    annual_values = {k: [] for k in ANNUAL_METRICS}
    for data in entity_annual.values():
        for k in ANNUAL_METRICS:
            v = _safe_float(data.get(k))
            if v is not None:
                annual_values[k].append(v)

    annual_medians = _median_aggregate(annual_values)
    if not annual_medians:
        return None

    out = {"ANNUAL_REPORT": annual_medians}

    # SHAREHOLDING: get entities that have shareholding extraction
    sh_result = await db.execute(
        select(Extraction.entity_id, Extraction.extracted_data)
        .join(Document, Extraction.document_id == Document.id)
        .where(
            Extraction.entity_id.in_(list(entity_annual.keys())),
            or_(
                Document.classified_type == "SHAREHOLDING",
                Document.doc_type == "SHAREHOLDING",
            ),
        )
    )
    sh_values = {k: [] for k in SHAREHOLDING_METRICS}
    for entity_id, data in sh_result.all():
        if not data:
            continue
        for k in SHAREHOLDING_METRICS:
            v = _safe_float(data.get(k))
            if v is not None:
                sh_values[k].append(v)
    sh_medians = _median_aggregate(sh_values)
    if sh_medians:
        out["SHAREHOLDING"] = sh_medians

    return out


async def get_peer_metrics_by_ids(
    entity_ids: list[int],
    db: AsyncSession,
) -> tuple[Optional[dict[str, dict[str, Any]]], list[int]]:
    """
    Get median metrics across the given entity IDs (peers).
    Returns (benchmark_extractions, list of entity_ids that had ANNUAL_REPORT data).
    """
    if not entity_ids:
        return None, []

    ext_result = await db.execute(
        select(Extraction.entity_id, Extraction.extracted_data)
        .join(Document, Extraction.document_id == Document.id)
        .where(
            Extraction.entity_id.in_(entity_ids),
            or_(
                Document.classified_type == "ANNUAL_REPORT",
                Document.doc_type == "ANNUAL_REPORT",
            ),
        )
    )
    entity_annual = {}
    for entity_id, extracted_data in ext_result.all():
        if entity_id not in entity_annual and extracted_data:
            entity_annual[entity_id] = extracted_data

    used_ids = list(entity_annual.keys())
    if not used_ids:
        return None, []

    annual_values = {k: [] for k in ANNUAL_METRICS}
    for data in entity_annual.values():
        for k in ANNUAL_METRICS:
            v = _safe_float(data.get(k))
            if v is not None:
                annual_values[k].append(v)

    annual_medians = _median_aggregate(annual_values)
    out = {"ANNUAL_REPORT": annual_medians} if annual_medians else {}

    sh_result = await db.execute(
        select(Extraction.extracted_data)
        .join(Document, Extraction.document_id == Document.id)
        .where(
            Extraction.entity_id.in_(used_ids),
            or_(
                Document.classified_type == "SHAREHOLDING",
                Document.doc_type == "SHAREHOLDING",
            ),
        )
    )
    sh_values = {k: [] for k in SHAREHOLDING_METRICS}
    for (extracted_data,) in sh_result.all():
        if not extracted_data:
            continue
        for k in SHAREHOLDING_METRICS:
            v = _safe_float(extracted_data.get(k))
            if v is not None:
                sh_values[k].append(v)
    sh_medians = _median_aggregate(sh_values)
    if sh_medians:
        out["SHAREHOLDING"] = sh_medians

    if not out:
        return None, []
    return out, used_ids
