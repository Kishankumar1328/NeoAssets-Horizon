from datetime import date, datetime
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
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
    UrgencyLevel,
    User,
)
from app.schemas.schemas import (
    ActionItemResponse,
    DashboardSummary,
    LifecycleTimelineItem,
    OemUrgencyItem,
    UrgencyBreakdownItem,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    plant_id: Optional[str] = Query(None),
    manufacturer_id: Optional[str] = Query(None),
    urgency_filter: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    org_id = current_user.organization_id

    # Total Plants
    plants_count_res = await db.execute(select(func.count(Plant.id)).where(Plant.organization_id == org_id))
    total_plants = plants_count_res.scalar() or 0

    # Base equipment query
    eq_query = (
        select(Equipment)
        .where(Equipment.organization_id == org_id)
        .options(selectinload(Equipment.lifecycle))
    )
    if plant_id and plant_id != "all":
        eq_query = eq_query.where(Equipment.plant_id == plant_id)
    if manufacturer_id and manufacturer_id != "all":
        eq_query = eq_query.where(Equipment.manufacturer_id == manufacturer_id)

    eq_res = await db.execute(eq_query)
    equipments = eq_res.scalars().all()

    total_equipment = len(equipments)
    critical_cnt = 0
    high_cnt = 0
    medium_cnt = 0
    low_cnt = 0
    unknown_cnt = 0
    researched_cnt = 0

    for eq in equipments:
        if eq.lifecycle:
            u = eq.lifecycle.urgency
            if u == UrgencyLevel.CRITICAL.value:
                critical_cnt += 1
            elif u == UrgencyLevel.HIGH.value:
                high_cnt += 1
            elif u == UrgencyLevel.MEDIUM.value:
                medium_cnt += 1
            elif u == UrgencyLevel.LOW.value:
                low_cnt += 1
            else:
                unknown_cnt += 1

            if eq.lifecycle.last_researched_at is not None:
                researched_cnt += 1
        else:
            unknown_cnt += 1

    coverage = round((researched_cnt / total_equipment) * 100, 1) if total_equipment > 0 else 0.0

    # Open Alerts
    alert_query = select(func.count(Alert.id)).where(
        Alert.organization_id == org_id,
        Alert.status.in_([AlertStatus.OPEN.value, AlertStatus.ACKNOWLEDGED.value]),
    )
    alert_res = await db.execute(alert_query)
    open_alerts = alert_res.scalar() or 0

    # Dynamic status banner
    if critical_cnt > 0:
        banner = {
            "type": "CRITICAL",
            "message": f"🚨 {critical_cnt} critical lifecycle risks detected across active plant operations.",
        }
    elif high_cnt > 0:
        banner = {
            "type": "WARNING",
            "message": f"⚠ {high_cnt} equipment items require attention within 90 days.",
        }
    else:
        banner = {
            "type": "SUCCESS",
            "message": "✓ All equipment is currently within supported lifecycle thresholds.",
        }

    return DashboardSummary(
        plants=total_plants,
        equipment=total_equipment,
        critical=critical_cnt,
        high=high_cnt,
        medium=medium_cnt,
        low=low_cnt,
        unknown=unknown_cnt,
        critical_plus_high=critical_cnt + high_cnt,
        research_coverage=coverage,
        researched_count=researched_cnt,
        open_alerts=open_alerts,
        status_banner=banner,
    )


@router.get("/timeline", response_model=List[LifecycleTimelineItem])
async def get_lifecycle_timeline(
    plant_id: Optional[str] = Query(None),
    manufacturer_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Equipment)
        .where(Equipment.organization_id == current_user.organization_id)
        .options(
            selectinload(Equipment.lifecycle),
            selectinload(Equipment.plant),
            selectinload(Equipment.manufacturer),
        )
    )
    if plant_id and plant_id != "all":
        query = query.where(Equipment.plant_id == plant_id)
    if manufacturer_id and manufacturer_id != "all":
        query = query.where(Equipment.manufacturer_id == manufacturer_id)

    res = await db.execute(query)
    equipments = res.scalars().all()

    timeline_items = []
    for eq in equipments:
        if not eq.lifecycle:
            continue
        lc = eq.lifecycle
        mfg = eq.manufacturer.name if eq.manufacturer else "Industrial OEM"
        p_name = eq.plant.name if eq.plant else "Main Plant"

        if lc.end_of_support_date:
            timeline_items.append(
                LifecycleTimelineItem(
                    year=lc.end_of_support_date.year,
                    date=str(lc.end_of_support_date),
                    event_type="End of Support",
                    equipment_id=eq.id,
                    model=eq.model,
                    manufacturer=mfg,
                    plant_name=p_name,
                    urgency=lc.urgency,
                )
            )
        elif lc.end_of_sale_date:
            timeline_items.append(
                LifecycleTimelineItem(
                    year=lc.end_of_sale_date.year,
                    date=str(lc.end_of_sale_date),
                    event_type="End of Sale",
                    equipment_id=eq.id,
                    model=eq.model,
                    manufacturer=mfg,
                    plant_name=p_name,
                    urgency=lc.urgency,
                )
            )

    timeline_items.sort(key=lambda x: x.date)
    return timeline_items


@router.get("/urgency", response_model=List[UrgencyBreakdownItem])
async def get_urgency_breakdown(
    plant_id: Optional[str] = Query(None),
    manufacturer_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Equipment)
        .where(Equipment.organization_id == current_user.organization_id)
        .options(selectinload(Equipment.lifecycle))
    )
    if plant_id and plant_id != "all":
        query = query.where(Equipment.plant_id == plant_id)
    if manufacturer_id and manufacturer_id != "all":
        query = query.where(Equipment.manufacturer_id == manufacturer_id)

    res = await db.execute(query)
    equipments = res.scalars().all()

    counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "UNKNOWN": 0}
    for eq in equipments:
        u = eq.lifecycle.urgency if eq.lifecycle else "UNKNOWN"
        if u in counts:
            counts[u] += 1
        else:
            counts["UNKNOWN"] += 1

    return [
        {"name": "CRITICAL", "value": counts["CRITICAL"], "color": "#ef4444"},
        {"name": "HIGH", "value": counts["HIGH"], "color": "#f97316"},
        {"name": "MEDIUM", "value": counts["MEDIUM"], "color": "#f59e0b"},
        {"name": "LOW", "value": counts["LOW"], "color": "#10b981"},
        {"name": "UNKNOWN", "value": counts["UNKNOWN"], "color": "#94a3b8"},
    ]


@router.get("/oem-urgency", response_model=List[OemUrgencyItem])
async def get_oem_urgency(
    plant_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Equipment)
        .where(Equipment.organization_id == current_user.organization_id)
        .options(selectinload(Equipment.manufacturer), selectinload(Equipment.lifecycle))
    )
    if plant_id and plant_id != "all":
        query = query.where(Equipment.plant_id == plant_id)

    res = await db.execute(query)
    equipments = res.scalars().all()

    mfg_map: Dict[str, Dict[str, int]] = {}
    for eq in equipments:
        mfg = eq.manufacturer.name if eq.manufacturer else "Other OEM"
        if mfg not in mfg_map:
            mfg_map[mfg] = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "UNKNOWN": 0, "total": 0}

        u = eq.lifecycle.urgency if eq.lifecycle else "UNKNOWN"
        mfg_map[mfg][u if u in mfg_map[mfg] else "UNKNOWN"] += 1
        mfg_map[mfg]["total"] += 1

    items = []
    for mfg, counts in mfg_map.items():
        items.append(
            OemUrgencyItem(
                manufacturer=mfg,
                critical=counts["CRITICAL"],
                high=counts["HIGH"],
                medium=counts["MEDIUM"],
                low=counts["LOW"],
                unknown=counts["UNKNOWN"],
                total=counts["total"],
            )
        )

    items.sort(key=lambda x: x.total, reverse=True)
    return items


@router.get("/action-items", response_model=List[ActionItemResponse])
async def get_action_items(
    limit: int = Query(10, ge=1, le=50),
    plant_id: Optional[str] = Query(None),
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
            selectinload(Equipment.alternatives),
        )
    )
    if plant_id and plant_id != "all":
        query = query.where(Equipment.plant_id == plant_id)

    res = await db.execute(query)
    equipments = res.scalars().all()

    # Filter items requiring action: CRITICAL, HIGH, or UNKNOWN
    action_items = []
    for eq in equipments:
        urgency = eq.lifecycle.urgency if eq.lifecycle else "UNKNOWN"
        if urgency in [UrgencyLevel.CRITICAL.value, UrgencyLevel.HIGH.value, UrgencyLevel.UNKNOWN.value]:
            has_alt = len(eq.alternatives) > 0
            research_status = "RESEARCHED" if eq.lifecycle and eq.lifecycle.last_researched_at else "UNRESEARCHED"

            action_items.append(
                ActionItemResponse(
                    equipment_id=eq.id,
                    asset_id=eq.asset_id,
                    model=eq.model,
                    manufacturer=eq.manufacturer.name if eq.manufacturer else "Industrial OEM",
                    category=eq.category or "General",
                    plant_name=eq.plant.name if eq.plant else "Main Site",
                    urgency=urgency,
                    lifecycle_status=eq.lifecycle.product_status if eq.lifecycle else "UNKNOWN",
                    end_of_support_date=eq.lifecycle.end_of_support_date if eq.lifecycle else None,
                    end_of_sale_date=eq.lifecycle.end_of_sale_date if eq.lifecycle else None,
                    alternative_available=has_alt,
                    research_status=research_status,
                )
            )

    # Sort: CRITICAL first, then HIGH, then UNKNOWN
    priority = {UrgencyLevel.CRITICAL.value: 0, UrgencyLevel.HIGH.value: 1, UrgencyLevel.UNKNOWN.value: 2}
    action_items.sort(key=lambda x: priority.get(x.urgency, 3))
    return action_items[:limit]
