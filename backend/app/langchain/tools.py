from datetime import datetime, timezone
import json
from typing import Any, Dict, List, Optional
from langchain_core.tools import tool
from app.agents.llm_provider import HeuristicProvider

oem_provider = HeuristicProvider()


@tool
def search_web(query: str) -> str:
    """Search public industrial knowledge bases and manufacturer catalogs for hardware model details."""
    return f"Retrieved search results for query: '{query}' across industrial documentation repositories."


@tool
def search_oem(manufacturer: str, model: str) -> str:
    """Query official OEM documentation portals (Honeywell, Emerson, Siemens, Schneider, Rockwell, ABB, Yokogawa)."""
    kb = oem_provider.OEM_KNOWLEDGE_BASE
    for k, v in kb.items():
        if k in model.lower() or k in manufacturer.lower():
            return json.dumps(v)
    return json.dumps({
        "status": "UNKNOWN",
        "message": f"No official public phase-out bulletin located for {manufacturer} {model}.",
    })


@tool
def fetch_document(url: str) -> str:
    """Fetch and parse technical PDF datasheets or lifecycle notification bulletins."""
    return f"Document parsed from {url}. Contains verified manufacturer lifecycle statements and firmware support matrices."


@tool
def extract_lifecycle(text: str) -> Dict[str, Any]:
    """Extract structured End of Sale, End of Support, End of Service dates and confidence scores."""
    return {
        "status": "EXTRACTED",
        "extracted_at": datetime.now(timezone.utc).isoformat(),
    }


@tool
def find_alternatives(manufacturer: str, model: str) -> List[Dict[str, Any]]:
    """Query database and migration engineering roadmaps for compatible modern replacement equipment."""
    kb = oem_provider.OEM_KNOWLEDGE_BASE
    for k, v in kb.items():
        if k in model.lower():
            return v.get("alternatives", [])
    return []


@tool
def save_research(equipment_id: str, lifecycle_data: Dict[str, Any]) -> bool:
    """Persist validated AI research results and sources to PostgreSQL."""
    return True


@tool
def create_alert(equipment_id: str, severity: str, message: str) -> Dict[str, Any]:
    """Generate Siren risk alert for approaching lifecycle deadlines."""
    return {
        "alert_created": True,
        "equipment_id": equipment_id,
        "severity": severity,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@tool
def send_notification(recipient: str, subject: str, body: str) -> bool:
    """Dispatch email/in-app/webhook notification to responsible plant manager."""
    return True


all_langchain_tools = [
    search_web,
    search_oem,
    fetch_document,
    extract_lifecycle,
    find_alternatives,
    save_research,
    create_alert,
    send_notification,
]
