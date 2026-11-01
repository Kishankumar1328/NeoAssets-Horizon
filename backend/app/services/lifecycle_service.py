from datetime import date, datetime, timezone
from typing import Optional, Tuple
from app.core.config import settings
from app.models.models import LifecycleStatus, UrgencyLevel


class LifecycleService:
    @staticmethod
    def calculate_urgency(
        end_of_support_date: Optional[date],
        end_of_service_date: Optional[date] = None,
        end_of_sale_date: Optional[date] = None,
        product_status: Optional[str] = None,
    ) -> Tuple[str, Optional[int]]:
        """
        Deterministic Lifecycle Urgency Engine:
        - If verified end_of_support or end_of_service exists:
            - days_remaining = target_date - today
            - days <= 30 (or <= 0): CRITICAL
            - 31 <= days <= 90: HIGH
            - 91 <= days <= 180: MEDIUM
            - days > 180: LOW
        - If product is explicitly OBSOLETE or END_OF_SUPPORT: CRITICAL
        - If no verified date exists: UNKNOWN
        """
        today = date.today()
        target_date = end_of_support_date or end_of_service_date or end_of_sale_date

        if target_date is not None:
            days_remaining = (target_date - today).days
            if days_remaining <= settings.CRITICAL_THRESHOLD_DAYS:
                return UrgencyLevel.CRITICAL.value, days_remaining
            elif days_remaining <= settings.HIGH_THRESHOLD_DAYS:
                return UrgencyLevel.HIGH.value, days_remaining
            elif days_remaining <= settings.MEDIUM_THRESHOLD_DAYS:
                return UrgencyLevel.MEDIUM.value, days_remaining
            else:
                return UrgencyLevel.LOW.value, days_remaining

        if product_status in [LifecycleStatus.OBSOLETE.value, LifecycleStatus.END_OF_SUPPORT.value]:
            return UrgencyLevel.CRITICAL.value, 0

        return UrgencyLevel.UNKNOWN.value, None

    @staticmethod
    def calculate_freshness(last_researched_at: Optional[datetime]) -> str:
        """
        Research Freshness:
        - Age < 30 days: FRESH
        - 30-90 days: AGING
        - > 90 days or None: STALE
        """
        if not last_researched_at:
            return "UNRESEARCHED"

        now = datetime.now(timezone.utc)
        if last_researched_at.tzinfo is None:
            last_researched_at = last_researched_at.replace(tzinfo=timezone.utc)

        age_days = (now - last_researched_at).days
        if age_days < settings.FRESH_DAYS:
            return "FRESH"
        elif age_days <= settings.AGING_DAYS:
            return "AGING"
        else:
            return "STALE"


lifecycle_service = LifecycleService()
