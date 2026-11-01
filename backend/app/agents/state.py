from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SourceEvidence(BaseModel):
    url: str
    title: str
    domain: Optional[str] = None
    source_type: str = "OEM_DOCUMENTATION"
    published_at: Optional[datetime] = None
    evidence_text: str
    confidence: float


class ExtractedLifecycle(BaseModel):
    product_status: str = "UNKNOWN"
    announcement_date: Optional[date] = None
    sale_start_date: Optional[date] = None
    end_of_sale_date: Optional[date] = None
    end_of_support_date: Optional[date] = None
    end_of_service_date: Optional[date] = None
    confidence: float = 0.0
    summary: str = ""
    evidence: List[SourceEvidence] = []


class ExtractedAlternative(BaseModel):
    manufacturer: str
    product_name: str
    model: str
    part_number: Optional[str] = None
    compatibility_status: str = "COMPATIBLE"
    compatibility_score: float = 0.85
    reason: str
    technical_notes: Optional[str] = None
    confidence: float = 0.85


class ResearchState(BaseModel):
    equipment_id: str
    organization_id: str
    asset_id: str
    manufacturer: str
    model: str
    part_number: Optional[str] = None
    category: Optional[str] = None

    # Search & retrieval state
    search_queries: List[str] = Field(default_factory=list)
    raw_sources: List[Dict[str, Any]] = Field(default_factory=list)

    # Agent outputs
    lifecycle_data: Optional[ExtractedLifecycle] = None
    alternatives: List[ExtractedAlternative] = Field(default_factory=list)

    # Status tracking
    current_agent: str = "Scout"
    logs: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    completed: bool = False
