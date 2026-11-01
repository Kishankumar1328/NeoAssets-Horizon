import logging
from app.agents.state import ResearchState
from app.services.lifecycle_service import lifecycle_service

logger = logging.getLogger(__name__)


class SirenAgent:
    """
    SIREN AGENT:
    Responsibilities:
    - Monitors research results and calculated lifecycle urgency
    - Flags high-risk lifecycle breaches and prepares alerts
    """
    name = "Siren"

    @classmethod
    async def process(cls, state: ResearchState) -> ResearchState:
        state.current_agent = cls.name
        if state.lifecycle_data:
            urgency, days_left = lifecycle_service.calculate_urgency(
                end_of_support_date=state.lifecycle_data.end_of_support_date,
                end_of_service_date=state.lifecycle_data.end_of_service_date,
                end_of_sale_date=state.lifecycle_data.end_of_sale_date,
                product_status=state.lifecycle_data.product_status,
            )
            state.logs.append(f"Siren risk analysis evaluated Urgency={urgency} (Days remaining: {days_left if days_left is not None else 'Unknown'})")
            if urgency in ["CRITICAL", "HIGH"]:
                state.logs.append(f"Siren generated proactive lifecycle alert for {state.model}")
        else:
            state.logs.append("Siren evaluated status as UNKNOWN (no lifecycle data available)")

        state.completed = True
        return state


siren_agent = SirenAgent()
