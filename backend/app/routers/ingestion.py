import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.entity import Entity
from app.models.document import Document
from app.schemas.ingestion import DocumentResponse, ApproveClassification
from app.services.classifier import classify_uploaded_document
from app.config import settings

router = APIRouter(prefix="/api/ingestion", tags=["ingestion"])

VALID_DOC_TYPES = ["ALM", "SHAREHOLDING", "BORROWING_PROFILE", "ANNUAL_REPORT", "PORTFOLIO_PERFORMANCE"]

@router.post("/{entity_id}/documents", response_model=DocumentResponse)
async def upload_document(
    entity_id: int,
    file: UploadFile = File(...),
    doc_type: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    # Verify entity exists
    result = await db.execute(select(Entity).where(Entity.id == entity_id))
    entity = result.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")

    # Save file
    entity_dir = os.path.join(settings.UPLOAD_DIR, str(entity_id))
    os.makedirs(entity_dir, exist_ok=True)
    file_path = os.path.join(entity_dir, file.filename)

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # Create document record
    doc = Document(
        entity_id=entity_id,
        original_filename=file.filename,
        file_path=file_path,
        doc_type=doc_type,
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    # Get page count
    try:
        import pdfplumber
        with pdfplumber.open(file_path) as pdf:
            doc.page_count = len(pdf.pages)
    except Exception:
        doc.page_count = 0

    # Classify document
    try:
        classification = await classify_uploaded_document(file_path, file.filename)
        doc.classified_type = classification.get("classified_type")
        doc.classification_confidence = classification.get("confidence")
        doc.classification_reasoning = classification.get("reasoning")
    except Exception as e:
        doc.classified_type = doc_type
        doc.classification_confidence = 0.0
        doc.classification_reasoning = f"Classification failed: {str(e)}"

    await db.commit()
    await db.refresh(doc)

    # Update entity status
    if entity.status == "onboarding":
        entity.status = "ingestion"
        await db.commit()

    return doc


@router.get("/{entity_id}/documents", response_model=list[DocumentResponse])
async def list_documents(entity_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Document).where(Document.entity_id == entity_id).order_by(Document.created_at)
    )
    return result.scalars().all()


@router.put("/{entity_id}/documents/{doc_id}/approve-classification", response_model=DocumentResponse)
async def approve_classification(
    entity_id: int,
    doc_id: int,
    data: ApproveClassification = None,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Document).where(Document.id == doc_id, Document.entity_id == entity_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    if data and data.override_type:
        doc.classified_type = data.override_type
        doc.classification_reasoning = f"Manually overridden to {data.override_type}"

    doc.is_approved = True
    await db.commit()
    await db.refresh(doc)
    return doc


@router.delete("/{entity_id}/documents/{doc_id}")
async def delete_document(entity_id: int, doc_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Document).where(Document.id == doc_id, Document.entity_id == entity_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Delete file
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)

    await db.delete(doc)
    await db.commit()
    return {"message": "Document deleted"}
