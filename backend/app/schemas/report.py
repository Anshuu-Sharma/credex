from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class ReportResponse(BaseModel):
    id: int
    entity_id: int
    sections: Any
    file_path: Optional[str] = None
    status: str
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ReportPreview(BaseModel):
    entity_name: str
    sections: dict
    score: Optional[dict] = None
    generated_at: str
