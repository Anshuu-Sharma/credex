from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.entity import Entity
from app.models.document import Document
from app.models.extraction import Extraction, SchemaDefinition
from app.schemas.extraction import (
    ExtractionResponse, ExtractionUpdate,
    SchemaCreate, SchemaUpdate, SchemaResponse
)
from app.services.extractor import extract_document_data
from app.services.schema_defaults import get_default_schema, get_all_default_schemas

router = APIRouter(prefix="/api/extraction", tags=["extraction"])


async def _get_entity(entity_id: int, db: AsyncSession) -> Entity:
    result = await db.execute(select(Entity).where(Entity.id == entity_id))
    entity = result.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity


@router.post("/{entity_id}/extract/{doc_id}", response_model=ExtractionResponse)
async def extract_single_document(entity_id: int, doc_id: int, db: AsyncSession = Depends(get_db)):
    """Extract data from a single document."""
    entity = await _get_entity(entity_id, db)

    result = await db.execute(
        select(Document).where(Document.id == doc_id, Document.entity_id == entity_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    doc_type = doc.classified_type or doc.doc_type

    # Check for custom schema
    schema_result = await db.execute(
        select(SchemaDefinition).where(
            SchemaDefinition.entity_id == entity_id,
            SchemaDefinition.doc_type == doc_type
        )
    )
    custom_schema_obj = schema_result.scalar_one_or_none()
    custom_schema = None
    if custom_schema_obj:
        custom_schema = {
            "schema_name": custom_schema_obj.schema_name,
            "doc_type": custom_schema_obj.doc_type,
            "fields": custom_schema_obj.fields,
        }

    extraction_result = await extract_document_data(doc.file_path, doc_type, custom_schema)

    # Check if extraction already exists and update it
    existing = await db.execute(
        select(Extraction).where(Extraction.document_id == doc_id)
    )
    extraction = existing.scalar_one_or_none()

    if extraction:
        extraction.extracted_data = extraction_result.get("extracted_data", {})
        extraction.confidence = extraction_result.get("confidence", 0.5)
        extraction.schema_name = extraction_result.get("schema_used", doc_type)
        extraction.user_edited = False
    else:
        extraction = Extraction(
            document_id=doc_id,
            entity_id=entity_id,
            schema_name=extraction_result.get("schema_used", doc_type),
            extracted_data=extraction_result.get("extracted_data", {}),
            confidence=extraction_result.get("confidence", 0.5),
        )
        db.add(extraction)

    # Update entity status
    if entity.status in ("onboarding", "ingestion"):
        entity.status = "extraction"

    await db.commit()
    await db.refresh(extraction)
    return extraction


@router.post("/{entity_id}/extract-all")
async def extract_all_documents(entity_id: int, db: AsyncSession = Depends(get_db)):
    """Extract data from all approved documents."""
    entity = await _get_entity(entity_id, db)

    result = await db.execute(
        select(Document).where(Document.entity_id == entity_id, Document.is_approved == True)
    )
    docs = result.scalars().all()

    if not docs:
        raise HTTPException(status_code=400, detail="No approved documents to extract")

    results = []
    for doc in docs:
        doc_type = doc.classified_type or doc.doc_type

        schema_result = await db.execute(
            select(SchemaDefinition).where(
                SchemaDefinition.entity_id == entity_id,
                SchemaDefinition.doc_type == doc_type
            )
        )
        custom_schema_obj = schema_result.scalar_one_or_none()
        custom_schema = None
        if custom_schema_obj:
            custom_schema = {
                "schema_name": custom_schema_obj.schema_name,
                "doc_type": custom_schema_obj.doc_type,
                "fields": custom_schema_obj.fields,
            }

        try:
            extraction_result = await extract_document_data(doc.file_path, doc_type, custom_schema)

            existing = await db.execute(
                select(Extraction).where(Extraction.document_id == doc.id)
            )
            extraction = existing.scalar_one_or_none()

            if extraction:
                extraction.extracted_data = extraction_result.get("extracted_data", {})
                extraction.confidence = extraction_result.get("confidence", 0.5)
                extraction.schema_name = extraction_result.get("schema_used", doc_type)
                extraction.user_edited = False
            else:
                extraction = Extraction(
                    document_id=doc.id,
                    entity_id=entity_id,
                    schema_name=extraction_result.get("schema_used", doc_type),
                    extracted_data=extraction_result.get("extracted_data", {}),
                    confidence=extraction_result.get("confidence", 0.5),
                )
                db.add(extraction)

            results.append({"document_id": doc.id, "status": "success", "filename": doc.original_filename})
        except Exception as e:
            results.append({"document_id": doc.id, "status": "error", "error": str(e), "filename": doc.original_filename})

    if entity.status in ("onboarding", "ingestion"):
        entity.status = "extraction"

    await db.commit()
    return {"results": results, "total": len(docs), "successful": sum(1 for r in results if r["status"] == "success")}

from app.worker import extract_document_task

@router.post("/{entity_id}/extract-all-async")
async def extract_all_documents_async(entity_id: int, db: AsyncSession = Depends(get_db)):
    """Extract data using Celery worker queue for heavy OCR parsing."""
    entity = await _get_entity(entity_id, db)
    result = await db.execute(
        select(Document).where(Document.entity_id == entity_id, Document.is_approved == True)
    )
    docs = result.scalars().all()
    if not docs:
        raise HTTPException(status_code=400, detail="No approved documents to extract")

    tasks = []
    for doc in docs:
        doc_type = doc.classified_type or doc.doc_type
        # Dispatch to celery
        task = extract_document_task.delay(doc.file_path, doc_type, None)
        tasks.append({"document_id": doc.id, "task_id": task.id})

    return {"message": "Extraction dispatched to Celery workers", "tasks": tasks}


@router.get("/{entity_id}/extractions", response_model=list[ExtractionResponse])
async def list_extractions(entity_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Extraction).where(Extraction.entity_id == entity_id).order_by(Extraction.created_at)
    )
    return result.scalars().all()


@router.put("/{entity_id}/extractions/{extraction_id}", response_model=ExtractionResponse)
async def update_extraction(
    entity_id: int, extraction_id: int, data: ExtractionUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Extraction).where(Extraction.id == extraction_id, Extraction.entity_id == entity_id)
    )
    extraction = result.scalar_one_or_none()
    if not extraction:
        raise HTTPException(status_code=404, detail="Extraction not found")

    extraction.extracted_data = data.extracted_data
    extraction.user_edited = data.user_edited
    await db.commit()
    await db.refresh(extraction)
    return extraction


@router.get("/{entity_id}/schemas", response_model=list[SchemaResponse])
async def list_schemas(entity_id: int, db: AsyncSession = Depends(get_db)):
    """List schemas: entity-specific + defaults."""
    result = await db.execute(
        select(SchemaDefinition).where(
            (SchemaDefinition.entity_id == entity_id) | (SchemaDefinition.entity_id == None)
        )
    )
    custom_schemas = list(result.scalars().all())

    # Add defaults that don't have custom overrides
    custom_doc_types = {s.doc_type for s in custom_schemas}
    defaults = get_all_default_schemas()

    default_schema_list = []
    for doc_type, schema in defaults.items():
        if doc_type not in custom_doc_types:
            default_schema_list.append(SchemaDefinition(
                id=0,
                entity_id=None,
                doc_type=doc_type,
                schema_name=schema["schema_name"],
                fields=schema["fields"],
                is_default=True,
            ))

    return custom_schemas + default_schema_list


@router.post("/{entity_id}/schemas", response_model=SchemaResponse)
async def create_schema(entity_id: int, data: SchemaCreate, db: AsyncSession = Depends(get_db)):
    schema = SchemaDefinition(
        entity_id=entity_id,
        doc_type=data.doc_type,
        schema_name=data.schema_name,
        fields=[f.model_dump() for f in data.fields],
        is_default=False,
    )
    db.add(schema)
    await db.commit()
    await db.refresh(schema)
    return schema


@router.put("/{entity_id}/schemas/{schema_id}", response_model=SchemaResponse)
async def update_schema(
    entity_id: int, schema_id: int, data: SchemaUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(SchemaDefinition).where(SchemaDefinition.id == schema_id)
    )
    schema = result.scalar_one_or_none()
    if not schema:
        raise HTTPException(status_code=404, detail="Schema not found")

    if data.schema_name:
        schema.schema_name = data.schema_name
    if data.fields is not None:
        schema.fields = [f.model_dump() for f in data.fields]

    await db.commit()
    await db.refresh(schema)
    return schema


@router.post("/{entity_id}/re-extract/{doc_id}", response_model=ExtractionResponse)
async def re_extract_document(entity_id: int, doc_id: int, db: AsyncSession = Depends(get_db)):
    """Re-extract a document with potentially updated schema."""
    return await extract_single_document(entity_id, doc_id, db)
