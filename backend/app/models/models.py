import uuid
from datetime import date, datetime, timezone
from enum import Enum
from typing import List, Optional
from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, TimestampMixin


class UserRole(str, Enum):
    ADMIN = "ADMIN"
    PLANT_MANAGER = "PLANT_MANAGER"
    ENGINEER = "ENGINEER"
    MAINTENANCE = "MAINTENANCE"
    VIEWER = "VIEWER"


class UrgencyLevel(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNKNOWN = "UNKNOWN"


class LifecycleStatus(str, Enum):
    ACTIVE = "ACTIVE"
    UNKNOWN = "UNKNOWN"
    END_OF_SALE = "END_OF_SALE"
    END_OF_SUPPORT = "END_OF_SUPPORT"
    END_OF_SERVICE = "END_OF_SERVICE"
    OBSOLETE = "OBSOLETE"


class ResearchJobStatus(str, Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class AlertStatus(str, Enum):
    OPEN = "OPEN"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"
    DISMISSED = "DISMISSED"


class AlertSeverity(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class Organization(Base, TimestampMixin):
    __tablename__ = "organizations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    industry: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    users: Mapped[List["User"]] = relationship("User", back_populates="organization", cascade="all, delete-orphan")
    plants: Mapped[List["Plant"]] = relationship("Plant", back_populates="organization", cascade="all, delete-orphan")
    equipment: Mapped[List["Equipment"]] = relationship("Equipment", back_populates="organization", cascade="all, delete-orphan")
    alerts: Mapped[List["Alert"]] = relationship("Alert", back_populates="organization", cascade="all, delete-orphan")
    imports: Mapped[List["Import"]] = relationship("Import", back_populates="organization", cascade="all, delete-orphan")
    agent_runs: Mapped[List["AgentRun"]] = relationship("AgentRun", back_populates="organization", cascade="all, delete-orphan")


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(50), default=UserRole.ADMIN.value, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="users")


class Plant(Base, TimestampMixin):
    __tablename__ = "plants"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    industry: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="plants")
    equipment: Mapped[List["Equipment"]] = relationship("Equipment", back_populates="plant", cascade="all, delete-orphan")


class Manufacturer(Base, TimestampMixin):
    __tablename__ = "manufacturers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    website: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    equipment: Mapped[List["Equipment"]] = relationship("Equipment", back_populates="manufacturer")


class Equipment(Base, TimestampMixin):
    __tablename__ = "equipment"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    plant_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("plants.id", ondelete="SET NULL"), nullable=True)
    manufacturer_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("manufacturers.id", ondelete="SET NULL"), nullable=True)

    asset_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    model: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    part_number: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    serial_number: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    subcategory: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    installation_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="OPERATIONAL", nullable=False)
    source_import_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("imports.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="equipment")
    plant: Mapped[Optional["Plant"]] = relationship("Plant", back_populates="equipment")
    manufacturer: Mapped[Optional["Manufacturer"]] = relationship("Manufacturer", back_populates="equipment")
    lifecycle: Mapped[Optional["EquipmentLifecycle"]] = relationship("EquipmentLifecycle", back_populates="equipment", uselist=False, cascade="all, delete-orphan")
    research_jobs: Mapped[List["ResearchJob"]] = relationship("ResearchJob", back_populates="equipment", cascade="all, delete-orphan")
    research_results: Mapped[List["ResearchResult"]] = relationship("ResearchResult", back_populates="equipment", cascade="all, delete-orphan")
    alternatives: Mapped[List["Alternative"]] = relationship("Alternative", back_populates="equipment", cascade="all, delete-orphan")
    alerts: Mapped[List["Alert"]] = relationship("Alert", back_populates="equipment", cascade="all, delete-orphan")


class EquipmentLifecycle(Base, TimestampMixin):
    __tablename__ = "equipment_lifecycle"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    equipment_id: Mapped[str] = mapped_column(String(36), ForeignKey("equipment.id", ondelete="CASCADE"), unique=True, nullable=False)

    product_status: Mapped[str] = mapped_column(String(50), default=LifecycleStatus.UNKNOWN.value, nullable=False)
    announcement_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    sale_start_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    end_of_sale_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    end_of_support_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    end_of_service_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    urgency: Mapped[str] = mapped_column(String(50), default=UrgencyLevel.UNKNOWN.value, nullable=False)
    replacement_status: Mapped[Optional[str]] = mapped_column(String(100), default="NOT_EVALUATED", nullable=True)
    replacement_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    last_researched_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    next_research_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    equipment: Mapped["Equipment"] = relationship("Equipment", back_populates="lifecycle")


class ResearchJob(Base, TimestampMixin):
    __tablename__ = "research_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    equipment_id: Mapped[str] = mapped_column(String(36), ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False)

    job_type: Mapped[str] = mapped_column(String(50), default="LIFECYCLE_RESEARCH", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default=ResearchJobStatus.QUEUED.value, nullable=False)
    agent_name: Mapped[str] = mapped_column(String(50), default="Sage", nullable=False)

    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    equipment: Mapped["Equipment"] = relationship("Equipment", back_populates="research_jobs")
    results: Mapped[List["ResearchResult"]] = relationship("ResearchResult", back_populates="job", cascade="all, delete-orphan")


class ResearchResult(Base, TimestampMixin):
    __tablename__ = "research_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    equipment_id: Mapped[str] = mapped_column(String(36), ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False)
    job_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("research_jobs.id", ondelete="SET NULL"), nullable=True)

    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    lifecycle_status: Mapped[str] = mapped_column(String(50), default=LifecycleStatus.UNKNOWN.value, nullable=False)
    support_status: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    structured_result: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    equipment: Mapped["Equipment"] = relationship("Equipment", back_populates="research_results")
    job: Mapped[Optional["ResearchJob"]] = relationship("ResearchJob", back_populates="results")
    sources: Mapped[List["ResearchSource"]] = relationship("ResearchSource", back_populates="research_result", cascade="all, delete-orphan")


class ResearchSource(Base, TimestampMixin):
    __tablename__ = "research_sources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    research_result_id: Mapped[str] = mapped_column(String(36), ForeignKey("research_results.id", ondelete="CASCADE"), nullable=False)

    url: Mapped[str] = mapped_column(String(1024), nullable=False)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    source_type: Mapped[str] = mapped_column(String(50), default="OEM_DOCUMENTATION", nullable=False)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    evidence_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    research_result: Mapped["ResearchResult"] = relationship("ResearchResult", back_populates="sources")


class Alternative(Base, TimestampMixin):
    __tablename__ = "alternatives"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    equipment_id: Mapped[str] = mapped_column(String(36), ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False)

    manufacturer: Mapped[str] = mapped_column(String(255), nullable=False)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    model: Mapped[str] = mapped_column(String(255), nullable=False)
    part_number: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    compatibility_status: Mapped[str] = mapped_column(String(50), default="COMPATIBLE", nullable=False)
    compatibility_score: Mapped[float] = mapped_column(Float, default=0.85, nullable=False)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    technical_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.85, nullable=False)

    equipment: Mapped["Equipment"] = relationship("Equipment", back_populates="alternatives")


class Alert(Base, TimestampMixin):
    __tablename__ = "alerts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    equipment_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("equipment.id", ondelete="CASCADE"), nullable=True)

    type: Mapped[str] = mapped_column(String(50), default="LIFECYCLE_ALERT", nullable=False)
    severity: Mapped[str] = mapped_column(String(50), default=AlertSeverity.HIGH.value, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default=AlertStatus.OPEN.value, nullable=False)

    trigger_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    due_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="alerts")
    equipment: Mapped[Optional["Equipment"]] = relationship("Equipment", back_populates="alerts")


class Import(Base, TimestampMixin):
    __tablename__ = "imports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    plant_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("plants.id", ondelete="SET NULL"), nullable=True)

    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False)
    # Company agent used for ingestion: HONEYWELL | SCHNEIDER | SIEMENS | ABB | UNKNOWN
    company_agent: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    total_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    valid_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    invalid_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duplicate_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    column_mapping: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="imports")
    rows: Mapped[List["ImportRow"]] = relationship("ImportRow", back_populates="import_job", cascade="all, delete-orphan")


class ImportRow(Base, TimestampMixin):
    __tablename__ = "import_rows"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    import_id: Mapped[str] = mapped_column(String(36), ForeignKey("imports.id", ondelete="CASCADE"), nullable=False)
    row_number: Mapped[int] = mapped_column(Integer, nullable=False)
    raw_data: Mapped[dict] = mapped_column(JSON, nullable=False)
    parsed_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False)
    validation_errors: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    import_job: Mapped["Import"] = relationship("Import", back_populates="rows")


class AgentRun(Base, TimestampMixin):
    __tablename__ = "agent_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)

    agent_name: Mapped[str] = mapped_column(String(50), nullable=False)  # Scout, Sage, Swap, Siren + new agents
    job_type: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="RUNNING", nullable=False)
    # Agent group for Agent Playground grouping: COMPANY_INGESTION | DATA_INTELLIGENCE | LIFECYCLE_INTELLIGENCE | OPERATIONS
    agent_group: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    input_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    output_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    organization: Mapped["Organization"] = relationship("Organization", back_populates="agent_runs")


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    user_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(36), nullable=False)
    old_value: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    new_value: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
