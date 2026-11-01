from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import Alert, AlertStatus, Equipment, Plant, User
from app.schemas.schemas import AlertAction, AlertResponse
from app.services.audit_service import audit_service

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("", response_model=List[AlertResponse])
async def list_alerts(
    status_filter: Optional[str] = Query(None, alias="status"),
    severity: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Alert)
        .where(Alert.organization_id == current_user.organization_id)
        .options(selectinload(Alert.equipment).selectinload(Equipment.plant))
        .order_by(Alert.trigger_date.desc())
        .limit(limit)
    )

    if status_filter and status_filter != "ALL":
        query = query.where(Alert.status == status_filter)
    if severity and severity != "ALL":
        query = query.where(Alert.severity == severity)

    result = await db.execute(query)
    alerts = result.scalars().all()

    response = []
    for a in alerts:
        p_name = a.equipment.plant.name if a.equipment and a.equipment.plant else "Main Site"
        response.append(
            AlertResponse(
                id=a.id,
                organization_id=a.organization_id,
                equipment_id=a.equipment_id,
                type=a.type,
                severity=a.severity,
                title=a.title,
                message=a.message,
                status=a.status,
                trigger_date=a.trigger_date,
                due_date=a.due_date,
                equipment_model=a.equipment.model if a.equipment else None,
                equipment_asset_id=a.equipment.asset_id if a.equipment else None,
                plant_name=p_name,
                created_at=a.created_at,
            )
        )
    return response


@router.post("/{alert_id}/action")
async def update_alert_status(
    alert_id: str,
    action_in: AlertAction,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Alert).where(Alert.id == alert_id, Alert.organization_id == current_user.organization_id)
    res = await db.execute(stmt)
    alert = res.scalars().first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    act = action_in.action.lower()
    now = datetime.now(timezone.utc)

    if act == "acknowledge":
        alert.status = AlertStatus.ACKNOWLEDGED.value
    elif act == "resolve":
        alert.status = AlertStatus.RESOLVED.value
        alert.resolved_at = now
        alert.resolved_by = current_user.name
    elif act == "dismiss":
        alert.status = AlertStatus.DISMISSED.value
        alert.resolved_at = now
        alert.resolved_by = current_user.name
    else:
        raise HTTPException(status_code=400, detail="Invalid action")

    await audit_service.log_action(
        db=db,
        organization_id=current_user.organization_id,
        action=f"ALERT_{act.upper()}",
        entity_type="ALERT",
        entity_id=alert.id,
        user_id=current_user.id,
    )
    await db.commit()
    return {"status": "success", "alert_id": alert_id, "new_status": alert.status}
