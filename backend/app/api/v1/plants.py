import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import Equipment, EquipmentLifecycle, Plant, UrgencyLevel, User
from app.schemas.schemas import PlantCreate, PlantResponse, PlantUpdate
from app.services.audit_service import audit_service

router = APIRouter(prefix="/plants", tags=["Plants"])


@router.get("", response_model=List[PlantResponse])
async def list_plants(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = (
        select(Plant)
        .where(Plant.organization_id == current_user.organization_id)
        .options(selectinload(Plant.equipment).selectinload(Equipment.lifecycle))
    )
    result = await db.execute(stmt)
    plants = result.scalars().all()

    response = []
    for p in plants:
        eq_list = p.equipment or []
        total_eq = len(eq_list)
        researched = sum(1 for e in eq_list if e.lifecycle and e.lifecycle.last_researched_at)
        coverage = round((researched / total_eq) * 100, 1) if total_eq > 0 else 0.0
        critical_cnt = sum(1 for e in eq_list if e.lifecycle and e.lifecycle.urgency == UrgencyLevel.CRITICAL.value)
        high_cnt = sum(1 for e in eq_list if e.lifecycle and e.lifecycle.urgency == UrgencyLevel.HIGH.value)

        p_res = PlantResponse(
            id=p.id,
            organization_id=p.organization_id,
            name=p.name,
            code=p.code,
            location=p.location,
            country=p.country,
            industry=p.industry,
            description=p.description,
            created_at=p.created_at,
            equipment_count=total_eq,
            research_coverage=coverage,
            critical_risks=critical_cnt,
            high_risks=high_cnt,
        )
        response.append(p_res)

    return response


@router.post("", response_model=PlantResponse)
async def create_plant(
    plant_in: PlantCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    plant = Plant(
        id=str(uuid.uuid4()),
        organization_id=current_user.organization_id,
        name=plant_in.name,
        code=plant_in.code,
        location=plant_in.location,
        country=plant_in.country,
        industry=plant_in.industry,
        description=plant_in.description,
    )
    db.add(plant)
    await audit_service.log_action(
        db=db,
        organization_id=current_user.organization_id,
        action="PLANT_CREATED",
        entity_type="PLANT",
        entity_id=plant.id,
        user_id=current_user.id,
        new_value=plant_in.model_dump(),
    )
    await db.commit()
    await db.refresh(plant)

    return PlantResponse(
        id=plant.id,
        organization_id=plant.organization_id,
        name=plant.name,
        code=plant.code,
        location=plant.location,
        country=plant.country,
        industry=plant.industry,
        description=plant.description,
        created_at=plant.created_at,
        equipment_count=0,
        research_coverage=0.0,
        critical_risks=0,
        high_risks=0,
    )


@router.get("/{plant_id}", response_model=PlantResponse)
async def get_plant(
    plant_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = (
        select(Plant)
        .where(Plant.id == plant_id, Plant.organization_id == current_user.organization_id)
        .options(selectinload(Plant.equipment).selectinload(Equipment.lifecycle))
    )
    result = await db.execute(stmt)
    plant = result.scalars().first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")

    eq_list = plant.equipment or []
    total_eq = len(eq_list)
    researched = sum(1 for e in eq_list if e.lifecycle and e.lifecycle.last_researched_at)
    coverage = round((researched / total_eq) * 100, 1) if total_eq > 0 else 0.0
    critical_cnt = sum(1 for e in eq_list if e.lifecycle and e.lifecycle.urgency == UrgencyLevel.CRITICAL.value)
    high_cnt = sum(1 for e in eq_list if e.lifecycle and e.lifecycle.urgency == UrgencyLevel.HIGH.value)

    return PlantResponse(
        id=plant.id,
        organization_id=plant.organization_id,
        name=plant.name,
        code=plant.code,
        location=plant.location,
        country=plant.country,
        industry=plant.industry,
        description=plant.description,
        created_at=plant.created_at,
        equipment_count=total_eq,
        research_coverage=coverage,
        critical_risks=critical_cnt,
        high_risks=high_cnt,
    )


@router.delete("/{plant_id}")
async def delete_plant(
    plant_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Plant).where(Plant.id == plant_id, Plant.organization_id == current_user.organization_id)
    res = await db.execute(stmt)
    plant = res.scalars().first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")

    await db.delete(plant)
    await audit_service.log_action(
        db=db,
        organization_id=current_user.organization_id,
        action="PLANT_DELETED",
        entity_type="PLANT",
        entity_id=plant_id,
        user_id=current_user.id,
    )
    await db.commit()
    return {"status": "success", "message": "Plant deleted"}
