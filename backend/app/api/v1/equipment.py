import io
import uuid
from typing import List, Optional
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import (
    Alert,
    AlertStatus,
    Alternative,
    Equipment,
    EquipmentLifecycle,
    LifecycleStatus,
    Manufacturer,
    Plant,
    ResearchResult,
    ResearchSource,
    UrgencyLevel,
    User,
)
from app.schemas.schemas import (
    AlternativeResponse,
    EquipmentCreate,
    EquipmentDetailResponse,
    EquipmentResponse,
    EquipmentUpdate,
    LifecycleResponse,
    ResearchSourceResponse,
)
from app.services.audit_service import audit_service

router = APIRouter(prefix="/equipment", tags=["Equipment"])


@router.get("", response_model=List[EquipmentResponse])
async def list_equipment(
    plant_id: Optional[str] = Query(None),
    manufacturer_id: Optional[str] = Query(None),
    urgency: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Equipment)
        .where(Equipment.organization_id == current_user.organization_id)
        .options(
            selectinload(Equipment.plant),
            selectinload(Equipment.manufacturer),
            selectinload(Equipment.lifecycle),
        )
    )

    if plant_id and plant_id != "all":
        query = query.where(Equipment.plant_id == plant_id)
    if manufacturer_id and manufacturer_id != "all":
        query = query.where(Equipment.manufacturer_id == manufacturer_id)
    if urgency and urgency != "ALL":
        query = query.join(Equipment.lifecycle).where(EquipmentLifecycle.urgency == urgency)
    if status_filter and status_filter != "ALL":
        query = query.where(Equipment.status == status_filter)

    if search:
        s = f"%{search.strip()}%"
        query = query.where(
            or_(
                Equipment.model.ilike(s),
                Equipment.asset_id.ilike(s),
                Equipment.part_number.ilike(s),
                Equipment.serial_number.ilike(s),
                Equipment.category.ilike(s),
                Equipment.location.ilike(s),
            )
        )

    query = query.order_by(Equipment.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(query)
    equipments = result.scalars().all()

    response = []
    for eq in equipments:
        lc_res = None
        if eq.lifecycle:
            lc_res = LifecycleResponse.model_validate(eq.lifecycle)

        eq_res = EquipmentResponse(
            id=eq.id,
            organization_id=eq.organization_id,
            plant_id=eq.plant_id,
            manufacturer_id=eq.manufacturer_id,
            plant_name=eq.plant.name if eq.plant else "Main Site",
            manufacturer_name=eq.manufacturer.name if eq.manufacturer else "Unknown OEM",
            asset_id=eq.asset_id,
            model=eq.model,
            part_number=eq.part_number,
            serial_number=eq.serial_number,
            category=eq.category,
            subcategory=eq.subcategory,
            quantity=eq.quantity,
            location=eq.location,
            installation_date=eq.installation_date,
            status=eq.status,
            lifecycle=lc_res,
            created_at=eq.created_at,
            updated_at=eq.updated_at,
        )
        response.append(eq_res)

    return response


@router.get("/export")
async def export_equipment_csv(
    plant_id: Optional[str] = Query(None),
    urgency: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Equipment)
        .where(Equipment.organization_id == current_user.organization_id)
        .options(
            selectinload(Equipment.plant),
            selectinload(Equipment.manufacturer),
            selectinload(Equipment.lifecycle),
        )
    )

    if plant_id and plant_id != "all":
        query = query.where(Equipment.plant_id == plant_id)
    if urgency and urgency != "ALL":
        query = query.join(Equipment.lifecycle).where(EquipmentLifecycle.urgency == urgency)

    result = await db.execute(query)
    equipments = result.scalars().all()

    data = []
    for eq in equipments:
        data.append(
            {
                "Asset ID": eq.asset_id,
                "Model": eq.model,
                "Manufacturer": eq.manufacturer.name if eq.manufacturer else "",
                "Part Number": eq.part_number or "",
                "Serial Number": eq.serial_number or "",
                "Plant": eq.plant.name if eq.plant else "",
                "Category": eq.category or "",
                "Quantity": eq.quantity,
                "Location": eq.location or "",
                "Lifecycle Status": eq.lifecycle.product_status if eq.lifecycle else "UNKNOWN",
                "Urgency": eq.lifecycle.urgency if eq.lifecycle else "UNKNOWN",
                "End of Support": str(eq.lifecycle.end_of_support_date) if eq.lifecycle and eq.lifecycle.end_of_support_date else "",
                "Confidence": f"{int(eq.lifecycle.confidence * 100)}%" if eq.lifecycle else "0%",
            }
        )

    df = pd.DataFrame(data)
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    response = Response(content=stream.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=neobram_equipment_inventory.csv"
    return response


@router.get("/{equipment_id}", response_model=EquipmentDetailResponse)
async def get_equipment(
    equipment_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = (
        select(Equipment)
        .where(Equipment.id == equipment_id, Equipment.organization_id == current_user.organization_id)
        .options(
            selectinload(Equipment.plant),
            selectinload(Equipment.manufacturer),
            selectinload(Equipment.lifecycle),
            selectinload(Equipment.alternatives),
            selectinload(Equipment.research_results).selectinload(ResearchResult.sources),
            selectinload(Equipment.alerts),
        )
    )
    result = await db.execute(stmt)
    eq = result.scalars().first()
    if not eq:
        raise HTTPException(status_code=404, detail="Equipment not found")

    lc_res = LifecycleResponse.model_validate(eq.lifecycle) if eq.lifecycle else None

    # Collect all verified sources across research runs
    sources_res = []
    for r in eq.research_results:
        for s in r.sources:
            sources_res.append(ResearchSourceResponse.model_validate(s))

    # Collect alternatives
    alts_res = [AlternativeResponse.model_validate(a) for a in eq.alternatives]

    # Open alerts count
    open_alerts = sum(1 for a in eq.alerts if a.status in [AlertStatus.OPEN.value, AlertStatus.ACKNOWLEDGED.value])

    return EquipmentDetailResponse(
        id=eq.id,
        organization_id=eq.organization_id,
        plant_id=eq.plant_id,
        manufacturer_id=eq.manufacturer_id,
        plant_name=eq.plant.name if eq.plant else "Main Site",
        manufacturer_name=eq.manufacturer.name if eq.manufacturer else "Unknown OEM",
        asset_id=eq.asset_id,
        model=eq.model,
        part_number=eq.part_number,
        serial_number=eq.serial_number,
        category=eq.category,
        subcategory=eq.subcategory,
        quantity=eq.quantity,
        location=eq.location,
        installation_date=eq.installation_date,
        status=eq.status,
        lifecycle=lc_res,
        created_at=eq.created_at,
        updated_at=eq.updated_at,
        alternatives=alts_res,
        sources=sources_res,
        open_alerts_count=open_alerts,
    )


@router.post("", response_model=EquipmentResponse)
async def create_equipment(
    eq_in: EquipmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Find or create manufacturer
    mfg_id = None
    if eq_in.manufacturer_name:
        mfg_name = eq_in.manufacturer_name.strip()
        mfg_norm = mfg_name.lower()
        mfg_stmt = select(Manufacturer).where(Manufacturer.normalized_name == mfg_norm)
        mfg_res = await db.execute(mfg_stmt)
        mfg = mfg_res.scalars().first()
        if not mfg:
            mfg = Manufacturer(
                id=str(uuid.uuid4()),
                name=mfg_name,
                normalized_name=mfg_norm,
            )
            db.add(mfg)
            await db.flush()
        mfg_id = mfg.id

    eq_id = str(uuid.uuid4())
    equipment = Equipment(
        id=eq_id,
        organization_id=current_user.organization_id,
        plant_id=eq_in.plant_id,
        manufacturer_id=mfg_id,
        asset_id=eq_in.asset_id,
        model=eq_in.model,
        part_number=eq_in.part_number,
        serial_number=eq_in.serial_number,
        category=eq_in.category or "General Equipment",
        subcategory=eq_in.subcategory,
        quantity=eq_in.quantity,
        location=eq_in.location,
        installation_date=eq_in.installation_date,
        status=eq_in.status,
    )
    db.add(equipment)

    lifecycle = EquipmentLifecycle(
        id=str(uuid.uuid4()),
        equipment_id=eq_id,
        product_status=LifecycleStatus.UNKNOWN.value,
        urgency=UrgencyLevel.UNKNOWN.value,
        confidence=0.0,
    )
    db.add(lifecycle)

    await audit_service.log_action(
        db=db,
        organization_id=current_user.organization_id,
        action="EQUIPMENT_CREATED",
        entity_type="EQUIPMENT",
        entity_id=eq_id,
        user_id=current_user.id,
        new_value=eq_in.model_dump(mode="json"),
    )

    await db.commit()
    return await get_equipment(equipment_id=eq_id, db=db, current_user=current_user)
