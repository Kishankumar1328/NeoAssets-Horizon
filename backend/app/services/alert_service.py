import uuid
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.models import (
    Alert,
    AlertSeverity,
    AlertStatus,
    Equipment,
    EquipmentLifecycle,
    UrgencyLevel,
)
from app.services.lifecycle_service import lifecycle_service


class AlertService:
    @staticmethod
    async def evaluate_and_generate_alerts(
        db: AsyncSession,
        organization_id: str,
        equipment_id: Optional[str] = None,
    ) -> List[Alert]:
        """
        Siren Proactive Risk Monitor:
        Scans equipment lifecycle data, detects approaching deadlines, and creates/updates alerts.
        """
        query = (
            select(Equipment)
            .where(Equipment.organization_id == organization_id)
            .options(
                selectinload(Equipment.lifecycle),
                selectinload(Equipment.plant),
                selectinload(Equipment.manufacturer),
            )
        )
        if equipment_id:
            query = query.where(Equipment.id == equipment_id)

        result = await db.execute(query)
        equipments = result.scalars().all()

        generated_alerts: List[Alert] = []

        for eq in equipments:
            if not eq.lifecycle:
                continue

            urgency, days_left = lifecycle_service.calculate_urgency(
                end_of_support_date=eq.lifecycle.end_of_support_date,
                end_of_service_date=eq.lifecycle.end_of_service_date,
                end_of_sale_date=eq.lifecycle.end_of_sale_date,
                product_status=eq.lifecycle.product_status,
            )

            # Update lifecycle urgency in DB
            eq.lifecycle.urgency = urgency

            # Only trigger alerts for CRITICAL or HIGH urgency
            if urgency in [UrgencyLevel.CRITICAL.value, UrgencyLevel.HIGH.value]:
                # Check if an open alert already exists for this equipment
                existing_alert_stmt = (
                    select(Alert)
                    .where(
                        Alert.equipment_id == eq.id,
                        Alert.status.in_([AlertStatus.OPEN.value, AlertStatus.ACKNOWLEDGED.value]),
                    )
                )
                existing_alert_res = await db.execute(existing_alert_stmt)
                existing_alert = existing_alert_res.scalars().first()

                mfg_name = eq.manufacturer.name if eq.manufacturer else "Unknown OEM"
                plant_name = eq.plant.name if eq.plant else "Main Site"

                if urgency == UrgencyLevel.CRITICAL.value:
                    severity = AlertSeverity.CRITICAL.value
                    if days_left is not None and days_left <= 0:
                        title = f"🚨 Critical EOL Reached — {mfg_name} {eq.model}"
                        message = f"Support has expired for {eq.model} (Asset: {eq.asset_id}) at {plant_name}. Immediate replacement required."
                    else:
                        title = f"🚨 Critical Lifecycle Risk — {mfg_name} {eq.model}"
                        message = f"Support expires in {days_left or '<30'} days for {eq.model} (Asset: {eq.asset_id}) at {plant_name}."
                else:
                    severity = AlertSeverity.HIGH.value
                    title = f"⚠ Support Ending Soon — {mfg_name} {eq.model}"
                    message = f"Upcoming lifecycle deadline in {days_left} days for {eq.model} (Asset: {eq.asset_id}) at {plant_name}."

                target_date = eq.lifecycle.end_of_support_date or eq.lifecycle.end_of_service_date or eq.lifecycle.end_of_sale_date

                if existing_alert:
                    existing_alert.severity = severity
                    existing_alert.title = title
                    existing_alert.message = message
                    existing_alert.due_date = target_date
                    generated_alerts.append(existing_alert)
                else:
                    new_alert = Alert(
                        id=str(uuid.uuid4()),
                        organization_id=organization_id,
                        equipment_id=eq.id,
                        type="LIFECYCLE_ALERT",
                        severity=severity,
                        title=title,
                        message=message,
                        status=AlertStatus.OPEN.value,
                        trigger_date=datetime.now(timezone.utc),
                        due_date=target_date,
                    )
                    db.add(new_alert)
                    generated_alerts.append(new_alert)

        await db.commit()
        return generated_alerts


alert_service = AlertService()
