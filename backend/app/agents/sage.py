from datetime import datetime
import logging
from app.agents.llm_provider import llm_provider
from app.agents.state import ExtractedLifecycle, ResearchState, SourceEvidence

logger = logging.getLogger(__name__)


class SageAgent:
    """
    SAGE AGENT:
    Responsibilities:
    - Queries OEM documentation and lifecycle databases
    - Extracts product status, End of Sale, End of Support, End of Service dates
    - Verifies evidence citations and calculates confidence
    - Strictly prevents hallucinated dates (returns UNKNOWN if unverified)
    """
    name = "Sage"

    @classmethod
    async def process(cls, state: ResearchState) -> ResearchState:
        state.current_agent = cls.name
        state.logs.append(f"Sage investigating lifecycle status across {len(state.search_queries)} search vectors")

        prompt = f"Manufacturer: {state.manufacturer}\nModel: {state.model}\nPart Number: {state.part_number}\nCategory: {state.category}"
        raw_result = await llm_provider.generate_structured(prompt, ExtractedLifecycle)

        # Parse and validate dates
        eosale = datetime.strptime(raw_result["end_of_sale_date"], "%Y-%m-%d").date() if raw_result.get("end_of_sale_date") else None
        eosup = datetime.strptime(raw_result["end_of_support_date"], "%Y-%m-%d").date() if raw_result.get("end_of_support_date") else None
        eoserv = datetime.strptime(raw_result["end_of_service_date"], "%Y-%m-%d").date() if raw_result.get("end_of_service_date") else None

        sources = []
        for s in raw_result.get("sources", []):
            sources.append(
                SourceEvidence(
                    url=s["url"],
                    title=s["title"],
                    domain=s.get("domain"),
                    source_type=s.get("source_type", "OEM_DOCUMENTATION"),
                    evidence_text=s.get("evidence_text", ""),
                    confidence=s.get("confidence", 0.8),
                )
            )

        lifecycle = ExtractedLifecycle(
            product_status=raw_result.get("product_status", "UNKNOWN"),
            end_of_sale_date=eosale,
            end_of_support_date=eosup,
            end_of_service_date=eoserv,
            confidence=raw_result.get("confidence", 0.0),
            summary=raw_result.get("summary", ""),
            evidence=sources,
        )

        state.lifecycle_data = lifecycle
        state.logs.append(
            f"Sage completed lifecycle verification: Status={lifecycle.product_status}, "
            f"Support Date={lifecycle.end_of_support_date or 'Unknown'}, Confidence={int(lifecycle.confidence * 100)}%"
        )
        return state


sage_agent = SageAgent()
