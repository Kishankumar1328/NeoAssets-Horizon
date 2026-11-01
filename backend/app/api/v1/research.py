import asyncio
import uuid
from typing import List, Optional
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.agents.orchestrator import agent_orchestrator
from app.api.deps import get_current_user
from app.core.database import AsyncSessionLocal, get_db
from app.models.models import (
    Equipment,
    EquipmentLifecycle,
    ResearchJob,
    ResearchJobStatus,
    UrgencyLevel,
    User,
)
from app.schemas.schemas import ResearchJobCreate, ResearchJobResponse

router = APIRouter(prefix="/research", tags=["Research"])


async def run_background_research(equipment_ids: List[str]):
    """Background task runner for agent research execution"""
    async with AsyncSessionLocal() as session:
        for eq_id in equipment_ids:
            try:
                await agent_orchestrator.run_lifecycle_research(db=session, equipment_id=eq_id)
            except Exception as e:
                print(f"Error researching {eq_id}: {e}")


@router.post("/equipment/{equipment_id}")
async def research_single_equipment(
    equipment_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Equipment).where(
        Equipment.id == equipment_id,
        Equipment.organization_id == current_user.organization_id,
    )
    res = await db.execute(stmt)
    equipment = res.scalars().first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")

    state = await agent_orchestrator.run_lifecycle_research(db=db, equipment_id=equipment_id)
    return {
        "status": "COMPLETED",
        "equipment_id": equipment_id,
        "product_status": state.lifecycle_data.product_status if state.lifecycle_data else "UNKNOWN",
        "confidence": state.lifecycle_data.confidence if state.lifecycle_data else 0.0,
        "logs": state.logs,
    }


@router.post("/batch")
async def trigger_batch_research(
    payload: ResearchJobCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Equipment.id).where(Equipment.organization_id == current_user.organization_id)

    if payload.equipment_ids:
        query = query.where(Equipment.id.in_(payload.equipment_ids))
    elif payload.plant_id:
        query = query.where(Equipment.plant_id == payload.plant_id)
    elif payload.filter_urgency == "CRITICAL":
        query = query.join(Equipment.lifecycle).where(EquipmentLifecycle.urgency == UrgencyLevel.CRITICAL.value)
    elif payload.filter_urgency == "UNRESEARCHED":
        query = query.join(Equipment.lifecycle).where(EquipmentLifecycle.last_researched_at.is_(None))

    res = await db.execute(query)
    target_ids = res.scalars().all()

    if not target_ids:
        return {"status": "NO_OP", "message": "No matching equipment found for research.", "queued_count": 0}

    # Queue background research
    background_tasks.add_task(run_background_research, list(target_ids))

    return {
        "status": "QUEUED",
        "message": f"Queued {len(target_ids)} equipment items for AI lifecycle research.",
        "queued_count": len(target_ids),
    }


@router.get("/jobs", response_model=List[ResearchJobResponse])
async def list_research_jobs(
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = (
        select(ResearchJob)
        .where(ResearchJob.organization_id == current_user.organization_id)
        .options(selectinload(ResearchJob.equipment))
        .order_by(ResearchJob.created_at.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    jobs = result.scalars().all()

    res = []
    for j in jobs:
        res.append(
            ResearchJobResponse(
                id=j.id,
                organization_id=j.organization_id,
                equipment_id=j.equipment_id,
                job_type=j.job_type,
                status=j.status,
                agent_name=j.agent_name,
                started_at=j.started_at,
                completed_at=j.completed_at,
                error_message=j.error_message,
                equipment_model=j.equipment.model if j.equipment else None,
                equipment_asset_id=j.equipment.asset_id if j.equipment else None,
                created_at=j.created_at,
            )
        )
    return res
