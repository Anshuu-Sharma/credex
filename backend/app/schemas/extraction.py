from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class ExtractionResponse(BaseModel):
    id: int
    document_id: int
    entity_id: int
    schema_name: str
    extracted_data: Any
    confidence: Optional[float] = None
    user_edited: bool
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ExtractionUpdate(BaseModel):
    extracted_data: Any
    user_edited: bool = True


class SchemaFieldDef(BaseModel):
    name: str
    type: str = "string"
    description: str = ""
    required: bool = False


class SchemaCreate(BaseModel):
    doc_type: str
    schema_name: str
    fields: list[SchemaFieldDef]


class SchemaUpdate(BaseModel):
    schema_name: Optional[str] = None
    fields: Optional[list[SchemaFieldDef]] = None


class SchemaResponse(BaseModel):
    id: int
    entity_id: Optional[int] = None
    doc_type: str
    schema_name: str
    fields: Any
    is_default: bool
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
