import logging
from app.agents.llm_provider import llm_provider
from app.agents.state import ExtractedAlternative, ResearchState

logger = logging.getLogger(__name__)


class SwapAgent:
    """
    SWAP AGENT:
    Responsibilities:
    - Finds potential replacement / alternative equipment for items requiring lifecycle attention
    - Analyzes backward compatibility and migration roadmap
    - Generates compatibility scores and technical notes
    """
    name = "Swap"

    @classmethod
    async def process(cls, state: ResearchState) -> ResearchState:
        state.current_agent = cls.name
        state.logs.append(f"Swap researching modern replacement alternatives for {state.model}")

        prompt = f"Find modern drop-in or migration replacement for {state.manufacturer} {state.model}"
        raw_result = await llm_provider.generate_structured(prompt, ExtractedAlternative)

        alternatives = []
        for alt in raw_result.get("alternatives", []):
            alternatives.append(
                ExtractedAlternative(
                    manufacturer=alt["manufacturer"],
                    product_name=alt["product_name"],
                    model=alt["model"],
                    part_number=alt.get("part_number"),
                    compatibility_status=alt.get("compatibility_status", "COMPATIBLE"),
                    compatibility_score=alt.get("compatibility_score", 0.85),
                    reason=alt.get("reason", "Successor generation hardware"),
                    technical_notes=alt.get("technical_notes"),
                    confidence=alt.get("confidence", 0.85),
                )
            )

        state.alternatives = alternatives
        state.logs.append(f"Swap identified {len(alternatives)} viable replacement options")
        return state


swap_agent = SwapAgent()
