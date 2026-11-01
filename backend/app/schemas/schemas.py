from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class TokenPayload(BaseModel):
    sub: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    organization_name: str
    role: Optional[str] = "ADMIN"


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    organization_id: str
    name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime


# Organization Schemas
class OrganizationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    slug: str
    industry: Optional[str] = None
    created_at: datetime


# Plant Schemas
class PlantBase(BaseModel):
    name: str
    code: str
    location: Optional[str] = None
    country: Optional[str] = None
    industry: Optional[str] = None
    description: Optional[str] = None


class PlantCreate(PlantBase):
    pass


class PlantUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    location: Optional[str] = None
    country: Optional[str] = None
    industry: Optional[str] = None
    description: Optional[str] = None


class PlantResponse(PlantBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    organization_id: str
    created_at: datetime
    equipment_count: Optional[int] = 0
    research_coverage: Optional[float] = 0.0
    critical_risks: Optional[int] = 0
    high_risks: Optional[int] = 0


# Manufacturer Schema
class ManufacturerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    normalized_name: str
    website: Optional[str] = None


# Equipment Lifecycle Schemas
class LifecycleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    product_status: str
    announcement_date: Optional[date] = None
    sale_start_date: Optional[date] = None
    end_of_sale_date: Optional[date] = None
    end_of_support_date: Optional[date] = None
    end_of_service_date: Optional[date] = None
    urgency: str
    replacement_status: Optional[str] = None
    replacement_notes: Optional[str] = None
    confidence: float
    last_researched_at: Optional[datetime] = None
    next_research_at: Optional[datetime] = None


# Research Source Schema
class ResearchSourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    url: str
    title: str
    domain: Optional[str] = None
    source_type: str
    published_at: Optional[datetime] = None
    retrieved_at: datetime
    evidence_text: Optional[str] = None
    confidence: float


# Alternative Schema
class AlternativeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    manufacturer: str
    product_name: str
    model: str
    part_number: Optional[str] = None
    compatibility_status: str
    compatibility_score: float
    reason: Optional[str] = None
    technical_notes: Optional[str] = None
    confidence: float
    created_at: datetime


# Equipment Schemas
class EquipmentBase(BaseModel):
    asset_id: str
    model: str
    part_number: Optional[str] = None
    serial_number: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    quantity: int = 1
    location: Optional[str] = None
    installation_date: Optional[date] = None
    status: str = "OPERATIONAL"


class EquipmentCreate(EquipmentBase):
    plant_id: Optional[str] = None
    manufacturer_name: Optional[str] = None


class EquipmentUpdate(BaseModel):
    asset_id: Optional[str] = None
    model: Optional[str] = None
    part_number: Optional[str] = None
    serial_number: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    quantity: Optional[int] = None
    location: Optional[str] = None
    installation_date: Optional[date] = None
    status: Optional[str] = None
    plant_id: Optional[str] = None


class EquipmentResponse(EquipmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    organization_id: str
    plant_id: Optional[str] = None
    manufacturer_id: Optional[str] = None
    plant_name: Optional[str] = None
    manufacturer_name: Optional[str] = None
    lifecycle: Optional[LifecycleResponse] = None
    created_at: datetime
    updated_at: datetime


class EquipmentDetailResponse(EquipmentResponse):
    alternatives: List[AlternativeResponse] = []
    research_results: List[Any] = []
    sources: List[ResearchSourceResponse] = []
    open_alerts_count: int = 0


# Research Job Schemas
class ResearchJobCreate(BaseModel):
    equipment_ids: Optional[List[str]] = None
    plant_id: Optional[str] = None
    filter_urgency: Optional[str] = None


class ResearchJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    organization_id: str
    equipment_id: str
    job_type: str
    status: str
    agent_name: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    equipment_model: Optional[str] = None
    equipment_asset_id: Optional[str] = None
    created_at: datetime


# Alert Schemas
class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    organization_id: str
    equipment_id: Optional[str] = None
    type: str
    severity: str
    title: str
    message: str
    status: str
    trigger_date: datetime
    due_date: Optional[date] = None
    equipment_model: Optional[str] = None
    equipment_asset_id: Optional[str] = None
    plant_name: Optional[str] = None
    created_at: datetime


class AlertAction(BaseModel):
    action: str  # acknowledge, resolve, dismiss


# Import Schemas
class ImportUploadResponse(BaseModel):
    import_id: str
    filename: str
    file_type: str
    headers: List[str]
    suggested_mapping: Dict[str, str]
    sample_rows: List[Dict[str, Any]]
    total_rows: int


class ColumnMappingCommit(BaseModel):
    mapping: Dict[str, str]  # standard_field -> uploaded_header
    plant_id: Optional[str] = None


class ImportPreviewResponse(BaseModel):
    import_id: str
    total_rows: int
    valid_rows: int
    invalid_rows: int
    duplicate_rows: int
    sample_valid: List[Dict[str, Any]]
    sample_errors: List[Dict[str, Any]]


class ImportCommitResponse(BaseModel):
    import_id: str
    imported_count: int
    status: str
    message: str


# Dashboard Schemas
class DashboardSummary(BaseModel):
    plants: int
    equipment: int
    critical: int
    high: int
    medium: int
    low: int
    unknown: int
    critical_plus_high: int
    research_coverage: float
    researched_count: int
    open_alerts: int
    status_banner: Dict[str, Any]


class LifecycleTimelineItem(BaseModel):
    year: int
    date: str
    event_type: str
    equipment_id: str
    model: str
    manufacturer: str
    plant_name: str
    urgency: str


class ActionItemResponse(BaseModel):
    equipment_id: str
    asset_id: str
    model: str
    manufacturer: str
    category: str
    plant_name: str
    urgency: str
    lifecycle_status: str
    end_of_support_date: Optional[date] = None
    end_of_sale_date: Optional[date] = None
    alternative_available: bool
    research_status: str


class UrgencyBreakdownItem(BaseModel):
    name: str
    value: int
    color: str


class OemUrgencyItem(BaseModel):
    manufacturer: str
    critical: int
    high: int
    medium: int
    low: int
    unknown: int
    total: int


# Agent Schemas
class AgentCard(BaseModel):
    name: str
    title: str
    role: str
    status: str  # ONLINE, BUSY, IDLE, ERROR
    actions_today: int
    success_rate: float
    last_activity: Optional[datetime] = None
    current_task: Optional[str] = None
    agent_group: Optional[str] = None  # COMPANY_INGESTION | DATA_INTELLIGENCE | LIFECYCLE_INTELLIGENCE | OPERATIONS


class AgentRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    agent_name: str
    job_type: str
    status: str
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    started_at: datetime
    completed_at: Optional[datetime] = None
    error: Optional[str] = None


# Settings Schema
class SettingsUpdate(BaseModel):
    critical_threshold_days: Optional[int] = None
    high_threshold_days: Optional[int] = None
    medium_threshold_days: Optional[int] = None
    fresh_days: Optional[int] = None
    aging_days: Optional[int] = None
    llm_provider: Optional[str] = None
    llm_model: Optional[str] = None
    llm_api_key: Optional[str] = None


# Company Ingestion / Normalization Schemas
class FieldMappingSuggestionSchema(BaseModel):
    canonical_field: str
    raw_header: str
    confidence: float
    match_reason: str
    is_critical: bool
    flagged: bool


class CompanyIngestionResponse(BaseModel):
    """Response schema for POST /agents/ingest."""
    import_id: Optional[str] = None
    filename: str
    detected_company: str           # HONEYWELL | SCHNEIDER | SIEMENS | ABB | UNKNOWN
    agent_used: str                 # Human-readable agent name
    file_type: str
    total_rows: int
    normalized_count: int
    warning_count: int
    low_confidence_fields: List[str]  # Fields needing user review (Universal Agent)
    suggested_mappings: List[FieldMappingSuggestionSchema]  # Non-empty for Universal Agent
    unmapped_columns: List[str]
    sample_records: List[Dict[str, Any]]
    requires_mapping_review: bool   # True when Universal Agent returns low-confidence fields
    logs: List[str]
