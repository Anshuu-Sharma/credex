from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import relationship

from app.database import Base


class Extraction(Base):
    __tablename__ = "extractions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    entity_id = Column(Integer, ForeignKey("entities.id"), nullable=False)
    schema_name = Column(String(100), nullable=False)
    extracted_data = Column(JSON, nullable=True)  # extracted key-value data
    confidence = Column(Float, nullable=True)
    user_edited = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    document = relationship("Document", back_populates="extractions")
    entity = relationship("Entity", back_populates="extractions")


class SchemaDefinition(Base):
    __tablename__ = "schema_definitions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_id = Column(Integer, ForeignKey("entities.id"), nullable=True)  # null = global default
    doc_type = Column(String(50), nullable=False)
    schema_name = Column(String(100), nullable=False)
    fields = Column(JSON, nullable=False)  # list of field definitions [{name, type, description, required}]
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    entity = relationship("Entity", back_populates="schema_definitions")
