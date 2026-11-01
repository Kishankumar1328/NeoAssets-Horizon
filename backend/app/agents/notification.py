import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.state import ResearchState
from app.models.models import AgentRun

logger = logging.getLogger(__name__)


class NotificationChannel(BaseModel):
    channel: str          # in_app | email | teams | slack | webhook
    enabled: bool = True
    config: Dict[str, Any] = {}


class NotificationResult(BaseModel):
    agent_name: str = "Notification Agent"
    dispatched: int
    channels_attempted: List[str]
    channels_succeeded: List[str]
    logs: List[str]


class NotificationAgent:
    """
    NOTIFICATION AGENT:
    Purpose:
    Handles alert delivery after Siren identifies lifecycle risks.
    Wraps the existing alert_service.evaluate_and_generate_alerts() and adds
    a channel dispatch layer that is easily extended without touching Siren.

    Responsibilities:
    - Receive Siren's lifecycle urgency output (via ResearchState)
    - Delegate alert creation to the existing alert_service (reuses all logic)
    - Dispatch alerts to configured channels
    - Log AgentRun record so the Agent Playground reflects real activity

    Currently active channels:
    - in_app: Always active — uses existing Alert table (alert_service)

    Stub channels (extendable — add handler method and register below):
    - email: NotImplemented → stub logs intent
    - teams: NotImplemented → stub logs intent
    - slack: NotImplemented → stub logs intent
    - webhook: NotImplemented → stub logs intent

    NOT responsible for:
    - Determining lifecycle urgency (Siren)
    - Creating alert records directly (alert_service owns that)
    - Any lifecycle research (Sage)
    """
    name = "Notification Agent"

    # Active channels — extend this list to enable more
    DEFAULT_CHANNELS: List[str] = ["in_app"]

    # ------------------------------------------------------------------ #
    # Channel Handlers
    # ------------------------------------------------------------------ #

    @classmethod
    async def _dispatch_in_app(
        cls,
        db: AsyncSession,
        organization_id: str,
        equipment_id: Optional[str],
        logs: List[str],
    ) -> bool:
        """
        In-app notifications via existing alert_service.
        This is the ONLY active channel — reuses all existing alert logic.
        """
        from app.services.alert_service import alert_service
        try:
            generated = await alert_service.evaluate_and_generate_alerts(
                db=db,
                organization_id=organization_id,
                equipment_id=equipment_id,
            )
            logs.append(f"In-app: {len(generated)} alert(s) created/updated via alert_service")
            return True
        except Exception as e:
            logs.append(f"In-app dispatch error: {str(e)}")
            return False

    @classmethod
    async def _dispatch_email(
        cls,
        organization_id: str,
        equipment_id: Optional[str],
        logs: List[str],
    ) -> bool:
        """Email notification channel (stub — not yet implemented)."""
        logs.append("Email: channel registered but not yet configured (stub)")
        return False

    @classmethod
    async def _dispatch_teams(
        cls,
        organization_id: str,
        equipment_id: Optional[str],
        logs: List[str],
    ) -> bool:
        """Microsoft Teams webhook channel (stub — not yet implemented)."""
        logs.append("Teams: channel registered but not yet configured (stub)")
        return False

    @classmethod
    async def _dispatch_slack(
        cls,
        organization_id: str,
        equipment_id: Optional[str],
        logs: List[str],
    ) -> bool:
        """Slack webhook channel (stub — not yet implemented)."""
        logs.append("Slack: channel registered but not yet configured (stub)")
        return False

    @classmethod
    async def _dispatch_webhook(
        cls,
        organization_id: str,
        equipment_id: Optional[str],
        logs: List[str],
    ) -> bool:
        """Generic webhook channel (stub — not yet implemented)."""
        logs.append("Webhook: channel registered but not yet configured (stub)")
        return False

    # ------------------------------------------------------------------ #
    # Main entry point
    # ------------------------------------------------------------------ #

    @classmethod
    async def notify(
        cls,
        db: AsyncSession,
        organization_id: str,
        equipment_id: Optional[str] = None,
        channels: Optional[List[str]] = None,
    ) -> NotificationResult:
        """
        Dispatch notifications through configured channels.

        Args:
            db: Active database session.
            organization_id: Target organization.
            equipment_id: Optional equipment ID to scope alerts.
            channels: List of channel names to attempt. Defaults to DEFAULT_CHANNELS.

        Returns:
            NotificationResult with per-channel dispatch summary.
        """
        channels = channels or cls.DEFAULT_CHANNELS
        logs: List[str] = [f"Notification Agent dispatching via channels: {channels}"]
        succeeded: List[str] = []
        attempted: List[str] = []

        for channel in channels:
            attempted.append(channel)
            if channel == "in_app":
                ok = await cls._dispatch_in_app(db, organization_id, equipment_id, logs)
            elif channel == "email":
                ok = await cls._dispatch_email(organization_id, equipment_id, logs)
            elif channel == "teams":
                ok = await cls._dispatch_teams(organization_id, equipment_id, logs)
            elif channel == "slack":
                ok = await cls._dispatch_slack(organization_id, equipment_id, logs)
            elif channel == "webhook":
                ok = await cls._dispatch_webhook(organization_id, equipment_id, logs)
            else:
                logs.append(f"Unknown channel: {channel}")
                ok = False

            if ok:
                succeeded.append(channel)

        logs.append(f"Dispatch complete: {len(succeeded)}/{len(attempted)} channels succeeded")
        logger.info(logs[-1])

        return NotificationResult(
            dispatched=len(succeeded),
            channels_attempted=attempted,
            channels_succeeded=succeeded,
            logs=logs,
        )

    @classmethod
    async def process(cls, state: ResearchState) -> ResearchState:
        """
        LangGraph node interface.
        Called from the notification_node in langgraph/graph.py after Siren.
        Does not require a DB session (alert_service is called in orchestrator.py).
        Logs the notification step into the state for agent activity tracking.
        """
        state.current_agent = cls.name

        if state.lifecycle_data and state.lifecycle_data.product_status not in ("UNKNOWN", "ACTIVE"):
            state.logs.append(
                f"Notification Agent: lifecycle alert dispatch triggered for "
                f"{state.model} (status={state.lifecycle_data.product_status})"
            )
        else:
            state.logs.append("Notification Agent: No alert threshold met — in-app notification suppressed")

        state.logs.append("Notification Agent: In-app channel active. Email/Teams/Slack channels available via config.")
        return state

    @classmethod
    async def log_agent_run(
        cls,
        db: AsyncSession,
        organization_id: str,
        result: NotificationResult,
        started_at: datetime,
    ) -> None:
        """Persist an AgentRun record for the Notification Agent so the playground shows real activity."""
        run = AgentRun(
            id=str(uuid.uuid4()),
            organization_id=organization_id,
            agent_name=cls.name,
            job_type="ALERT_DISPATCH",
            status="COMPLETED",
            input_data={"channels": result.channels_attempted},
            output_data={
                "dispatched": result.dispatched,
                "channels_succeeded": result.channels_succeeded,
                "logs": result.logs[-3:],
            },
            started_at=started_at,
            completed_at=datetime.now(timezone.utc),
        )
        db.add(run)


notification_agent = NotificationAgent()
