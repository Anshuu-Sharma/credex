from pydantic import BaseModel
from typing import Optional, Any, Literal
from datetime import datetime

class ResearchFindingResponse(BaseModel):
    id: int
    entity_id: int
    category: str
    title: str
    summary: str
    source_url: Optional[str] = None
    sentiment_score: Optional[float] = None
    sentiment_label: Optional[str] = None
    risk_level: str
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

class CreditScoreResponse(BaseModel):
    id: int
    entity_id: int
    character_score: float
    capacity_score: float
    capital_score: float
    collateral_score: float
    conditions_score: float
    total_score: float
    rating: str
    decision: str
    reasoning: Any
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

class CrossVerificationResult(BaseModel):
    check: str
    severity: str
    message: str
    sources: list[str]


class PeerCandidateResponse(BaseModel):
    id: int
    company_name: str
    sector: Optional[str] = None

    model_config = {"from_attributes": True}


class CompareScoreRequest(BaseModel):
    benchmark: str  # "industry" | "competitors"
    peer_ids: Optional[list[int]] = None  # required when benchmark == "competitors"


class PeerSummaryItem(BaseModel):
    id: int
    company_name: str


class CompareScoreResponse(BaseModel):
    """Same as CreditScoreResponse plus benchmark metadata and benchmark Five Cs for radar."""
    id: Optional[int] = None
    entity_id: int
    character_score: float
    capacity_score: float
    capital_score: float
    collateral_score: float
    conditions_score: float
    total_score: float
    rating: str
    decision: str
    reasoning: Any
    benchmark_type: Optional[str] = None  # "industry" | "competitors"
    benchmark_label: Optional[str] = None  # e.g. "Sector median" or "3 peers"
    peer_summary: Optional[list[PeerSummaryItem]] = None
    # Benchmark Five Cs for dual radar (same order: character, capacity, capital, collateral, conditions)
    benchmark_character_score: Optional[float] = None
    benchmark_capacity_score: Optional[float] = None
    benchmark_capital_score: Optional[float] = None
    benchmark_collateral_score: Optional[float] = None
    benchmark_conditions_score: Optional[float] = None


# Stress test / digital twin
class StressRequest(BaseModel):
    scenario: Literal["revenue_down", "inflation_up"]
    revenue_shock_pct: Optional[int] = 10
    rate_increase_bps: Optional[int] = 100


class StressScoreSnapshot(BaseModel):
    total_score: Optional[float] = None
    rating: Optional[str] = None
    decision: Optional[str] = None
    character_score: Optional[float] = None
    capacity_score: Optional[float] = None
    capital_score: Optional[float] = None
    collateral_score: Optional[float] = None
    conditions_score: Optional[float] = None


class DebtServicingAbility(BaseModel):
    label: str
    score: int


class DefaultProbability(BaseModel):
    label: str
    band: str
    description: str


class StressInsightItem(BaseModel):
    type: str
    title: str
    detail: str
    direction: Literal["worse", "better", "neutral"]


class StressedSnapshot(StressScoreSnapshot):
    debt_servicing_ability: DebtServicingAbility
    default_probability: DefaultProbability


class StressResponse(BaseModel):
    base: StressScoreSnapshot
    stressed: StressedSnapshot
    scenario: str
    scenario_params: dict
    scenario_label: str
    key_insights: list[StressInsightItem]


class StressBatchRequest(BaseModel):
    scenarios: list[StressRequest]


class StressBatchResponse(BaseModel):
    results: list[StressResponse]
    cumulative: Optional[StressResponse] = None  # when 2+ scenarios: combined impact
