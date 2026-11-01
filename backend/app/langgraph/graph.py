import logging
from typing import Literal
from langgraph.graph import END, START, StateGraph
from app.agents.scout import scout_agent
from app.agents.sage import sage_agent
from app.agents.swap import swap_agent
from app.agents.siren import siren_agent
from app.agents.notification import notification_agent
from app.agents.state import ResearchState

logger = logging.getLogger(__name__)


# 1. Node definitions
async def scout_node(state: ResearchState) -> ResearchState:
    """Scout Agent Node: Analyzes hardware inventory, normalizes part numbers, formats search targets"""
    logger.info(f"[LangGraph: Scout] Ingesting & normalizing {state.manufacturer} {state.model}")
    return await scout_agent.process(state)


async def sage_node(state: ResearchState) -> ResearchState:
    """Sage Agent Node: Multi-source research across OEM databases, extracting verified dates & evidence"""
    logger.info(f"[LangGraph: Sage] Querying OEM lifecycle records for {state.model}")
    return await sage_agent.process(state)


async def validation_node(state: ResearchState) -> ResearchState:
    """Validation Node: Anti-hallucination confidence filter & evidence check"""
    logger.info("[LangGraph: Validation] Validating research evidence and confidence scores")
    if not state.lifecycle_data or state.lifecycle_data.confidence < 0.3:
        state.logs.append("Validation Node: Unverified or low-confidence date detected -> Marked UNKNOWN (Zero Hallucination)")
        if state.lifecycle_data:
            state.lifecycle_data.product_status = "UNKNOWN"
    else:
        state.logs.append(f"Validation Node: Evidence verified (Confidence: {int(state.lifecycle_data.confidence * 100)}%)")
    return state


async def swap_node(state: ResearchState) -> ResearchState:
    """Swap Agent Node: Researches modern drop-in and migration replacement alternatives"""
    logger.info(f"[LangGraph: Swap] Evaluating replacement hardware for {state.model}")
    return await swap_agent.process(state)


async def siren_node(state: ResearchState) -> ResearchState:
    """Siren Agent Node: Assesses deterministic lifecycle urgency and evaluates proactive alert generation"""
    logger.info(f"[LangGraph: Siren] Assessing risk thresholds for {state.model}")
    return await siren_agent.process(state)


async def notification_node(state: ResearchState) -> ResearchState:
    """Notification Agent Node: Logs notification intent and delegates delivery to alert_service via orchestrator"""
    logger.info(f"[LangGraph: Notification] Processing alert dispatch for {state.model}")
    return await notification_agent.process(state)


# 2. Conditional Routing Logic
def is_replacement_required(state: ResearchState) -> Literal["swap_node", "siren_node"]:
    """Conditional Edge: If equipment is obsolete, end of support, or critical/high risk -> invoke Swap Agent"""
    if not state.lifecycle_data:
        return "siren_node"

    status = state.lifecycle_data.product_status
    if status in ["OBSOLETE", "END_OF_SUPPORT", "END_OF_SALE", "END_OF_SERVICE"]:
        return "swap_node"
    return "siren_node"


# 3. Build & Compile StateGraph
def build_lifecycle_research_graph() -> StateGraph:
    workflow = StateGraph(ResearchState)

    # Add Nodes
    workflow.add_node("scout_node", scout_node)
    workflow.add_node("sage_node", sage_node)
    workflow.add_node("validation_node", validation_node)
    workflow.add_node("swap_node", swap_node)
    workflow.add_node("siren_node", siren_node)
    workflow.add_node("notification_node", notification_node)

    # Add Edges
    workflow.add_edge(START, "scout_node")
    workflow.add_edge("scout_node", "sage_node")
    workflow.add_edge("sage_node", "validation_node")

    # Conditional Branching
    workflow.add_conditional_edges(
        "validation_node",
        is_replacement_required,
        {
            "swap_node": "swap_node",
            "siren_node": "siren_node",
        },
    )

    workflow.add_edge("swap_node", "siren_node")
    workflow.add_edge("siren_node", "notification_node")
    workflow.add_edge("notification_node", END)

    return workflow.compile()


neobram_lifecycle_graph = build_lifecycle_research_graph()
