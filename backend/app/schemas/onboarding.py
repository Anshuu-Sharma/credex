from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
import re

class EntityCreate(BaseModel):
    company_name: str = Field(..., min_length=2, max_length=255)
    cin: Optional[str] = Field(None, description="Corporate Identity Number")
    pan: Optional[str] = Field(None, description="PAN Number")
    sector: Optional[str] = None
    incorporation_date: Optional[str] = None
    annual_turnover: Optional[float] = Field(None, ge=0, description="In INR Crores")
    loan_type: Optional[str] = None
    loan_amount: Optional[float] = Field(None, ge=0, description="In INR Crores")
    loan_tenure_months: Optional[int] = Field(None, ge=1, le=360)
    interest_rate: Optional[float] = Field(None, ge=0, le=50)

    @field_validator('cin')
    @classmethod
    def validate_cin(cls, v):
        if v and not re.match(r'^[A-Z]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}$', v):
            raise ValueError('Invalid CIN format. Expected format: U12345AB1234ABC123456')
        return v

    @field_validator('pan')
    @classmethod
    def validate_pan(cls, v):
        if v and not re.match(r'^[A-Z]{5}\d{4}[A-Z]$', v):
            raise ValueError('Invalid PAN format. Expected format: ABCDE1234F')
        return v

class EntityUpdate(BaseModel):
    company_name: Optional[str] = Field(None, min_length=2, max_length=255)
    cin: Optional[str] = None
    pan: Optional[str] = None
    sector: Optional[str] = None
    incorporation_date: Optional[str] = None
    annual_turnover: Optional[float] = Field(None, ge=0)
    loan_type: Optional[str] = None
    loan_amount: Optional[float] = Field(None, ge=0)
    loan_tenure_months: Optional[int] = Field(None, ge=1, le=360)
    interest_rate: Optional[float] = Field(None, ge=0, le=50)
    status: Optional[str] = None

class EntityResponse(BaseModel):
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

    model_config = {"from_attributes": True}
