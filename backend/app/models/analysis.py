from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import relationship

from app.database import Base


class ResearchFinding(Base):
    __tablename__ = "research_findings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_id = Column(Integer, ForeignKey("entities.id"), nullable=False)
    category = Column(String(50), nullable=False)  # news / litigation / rating / regulatory
    title = Column(String(500), nullable=False)
    summary = Column(Text, nullable=True)
    source_url = Column(String(1000), nullable=True)
    sentiment_score = Column(Float, nullable=True)
    sentiment_label = Column(String(20), nullable=True)
    risk_level = Column(String(10), nullable=True)  # HIGH / MEDIUM / LOW
    created_at = Column(DateTime, server_default=func.now())

    entity = relationship("Entity", back_populates="research_findings")


class CreditScore(Base):
    __tablename__ = "credit_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_id = Column(Integer, ForeignKey("entities.id"), unique=True, nullable=False)
    character_score = Column(Float, nullable=True)
    capacity_score = Column(Float, nullable=True)
    capital_score = Column(Float, nullable=True)
    collateral_score = Column(Float, nullable=True)
    conditions_score = Column(Float, nullable=True)
    total_score = Column(Float, nullable=True)
    rating = Column(String(10), nullable=True)
    decision = Column(String(50), nullable=True)
    reasoning = Column(JSON, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    entity = relationship("Entity", back_populates="credit_score")


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_id = Column(Integer, ForeignKey("entities.id"), nullable=False)
    sections = Column(JSON, nullable=True)
    file_path = Column(String(500), nullable=True)
    status = Column(String(20), default="generating", nullable=False)  # generating / completed / failed
    created_at = Column(DateTime, server_default=func.now())

    entity = relationship("Entity", back_populates="reports")
