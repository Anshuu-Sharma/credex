from sqlalchemy import Column, Integer, String, Float, DateTime, func
from sqlalchemy.orm import relationship

from app.database import Base


class Entity(Base):
    __tablename__ = "entities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String(255), nullable=False)
    cin = Column(String(21), nullable=True)
    pan = Column(String(10), nullable=True)
    sector = Column(String(100), nullable=True)
    incorporation_date = Column(String(20), nullable=True)
    annual_turnover = Column(Float, nullable=True)  # in INR Crores
    loan_type = Column(String(100), nullable=True)
    loan_amount = Column(Float, nullable=True)  # in INR Crores
    loan_tenure_months = Column(Integer, nullable=True)
    interest_rate = Column(Float, nullable=True)
    status = Column(String(20), default="onboarding", nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    documents = relationship("Document", back_populates="entity", cascade="all, delete-orphan")
    extractions = relationship("Extraction", back_populates="entity", cascade="all, delete-orphan")
    schema_definitions = relationship("SchemaDefinition", back_populates="entity", cascade="all, delete-orphan")
    research_findings = relationship("ResearchFinding", back_populates="entity", cascade="all, delete-orphan")
    credit_score = relationship("CreditScore", back_populates="entity", uselist=False, cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="entity", cascade="all, delete-orphan")
