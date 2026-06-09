from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class DocumentResponse(BaseModel):
    id: int
    entity_id: int
    original_filename: str
    file_path: str
    doc_type: str
    classified_type: Optional[str] = None
    classification_confidence: Optional[float] = None
    classification_reasoning: Optional[str] = None
    is_approved: bool
    page_count: Optional[int] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

class ClassificationOverride(BaseModel):
    classified_type: str

class ApproveClassification(BaseModel):
    override_type: Optional[str] = None
