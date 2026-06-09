from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.entity import Entity
from app.schemas.onboarding import EntityCreate, EntityUpdate, EntityResponse

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])

SECTORS = [
    "Information Technology", "Banking & Financial Services", "Pharmaceuticals",
    "Manufacturing", "Automobile", "FMCG", "Telecommunications",
    "Energy & Power", "Infrastructure & Construction", "Real Estate",
    "Healthcare", "Education", "Agriculture & Allied", "Textiles",
    "Chemicals & Petrochemicals", "Metals & Mining", "Media & Entertainment",
    "Logistics & Transportation", "Retail & E-commerce", "Others"
]

LOAN_TYPES = [
    "Term Loan", "Working Capital", "Cash Credit / Overdraft (CC/OD)",
    "Letter of Credit (LC)", "Bank Guarantee (BG)", "Bill Discounting",
    "Project Finance", "External Commercial Borrowing (ECB)",
    "Non-Convertible Debenture (NCD)", "Commercial Paper (CP)"
]

@router.get("/sectors")
async def get_sectors():
    return SECTORS

@router.get("/loan-types")
async def get_loan_types():
    return LOAN_TYPES

@router.post("/entities", response_model=EntityResponse)
async def create_entity(data: EntityCreate, db: AsyncSession = Depends(get_db)):
    entity = Entity(**data.model_dump(exclude_none=True))
    db.add(entity)
    await db.commit()
    await db.refresh(entity)
    return entity

@router.get("/entities/{entity_id}", response_model=EntityResponse)
async def get_entity(entity_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Entity).where(Entity.id == entity_id))
    entity = result.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity

@router.put("/entities/{entity_id}", response_model=EntityResponse)
async def update_entity(entity_id: int, data: EntityUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Entity).where(Entity.id == entity_id))
    entity = result.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    for key, value in data.model_dump(exclude_none=True).items():
        setattr(entity, key, value)
    await db.commit()
    await db.refresh(entity)
    return entity

@router.get("/entities", response_model=list[EntityResponse])
async def list_entities(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Entity).order_by(Entity.created_at.desc()))
    return result.scalars().all()
