from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CreditScoreSummary(BaseModel):
    total_score: Optional[float] = None
    rating: Optional[str] = None
    decision: Optional[str] = None
    character_score: Optional[float] = None
    capacity_score: Optional[float] = None
    capital_score: Optional[float] = None
    collateral_score: Optional[float] = None
    conditions_score: Optional[float] = None

    model_config = {"from_attributes": True}


class ExtractionHighlights(BaseModel):
    revenue: Optional[float] = None
    ebitda: Optional[float] = None
    net_worth: Optional[float] = None
    total_debt: Optional[float] = None


class DashboardEntityResponse(BaseModel):
    id: int
    company_name: str
    cin: Optional[str] = None
    pan: Optional[str] = None
    sector: Optional[str] = None
    incorporation_date: Optional[str] = None
    annual_turnover: Optional[float] = None
    loan_type: Optional[str] = None
    loan_amount: Optional[float] = None
    loan_tenure_months: Optional[int] = None
    interest_rate: Optional[float] = None
    status: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    credit_score: Optional[CreditScoreSummary] = None
    report_snippet: Optional[str] = None
    extraction_highlights: Optional[ExtractionHighlights] = None

    model_config = {"from_attributes": True}
