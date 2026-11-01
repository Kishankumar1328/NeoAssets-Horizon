import logging
import re
from datetime import date, datetime
from typing import Any, Dict, List, Optional

import pandas as pd
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class NormalizedEquipmentRecord(BaseModel):
    """
    The shared canonical output schema that every company agent must produce.
    All fields map directly to the Neobram Equipment database model.
    Reuses the same field names as EquipmentBase in schemas.py.
    """
    manufacturer: str = "Unknown OEM"
    asset_id: Optional[str] = None
    model: Optional[str] = None
    part_number: Optional[str] = None
    serial_number: Optional[str] = None
    category: str = "General Equipment"
    plant: Optional[str] = None       # matched to Plant.name
    location: Optional[str] = None
    installation_date: Optional[date] = None
    quantity: int = 1
    status: str = "OPERATIONAL"
    # Normalization metadata
    source_company: str = "UNKNOWN"   # e.g. HONEYWELL, SCHNEIDER, ABB, UNKNOWN
    normalization_warnings: List[str] = []


class NormalizationResult(BaseModel):
    agent_name: str = "Normalization Agent"
    source_company: str
    total_input: int
    normalized_count: int
    skipped_count: int
    warning_count: int
    records: List[NormalizedEquipmentRecord]
    logs: List[str]


def _coerce_str(val: Any) -> Optional[str]:
    """Strip and coerce a value to a clean string or None."""
    if val is None:
        return None
    s = str(val).strip()
    return s if s and s.lower() not in ("nan", "none", "null", "") else None


def _coerce_int(val: Any, default: int = 1) -> int:
    """Coerce a value to int with a default fallback."""
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return default


def _parse_date(val: Any) -> Optional[date]:
    """Parse a date value from various formats (replicates import_service.parse_date)."""
    if val is None:
        return None
    if isinstance(val, date) and not isinstance(val, datetime):
        return val
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, pd.Timestamp):
        return val.date()
    try:
        return pd.to_datetime(str(val).strip()).date()
    except Exception:
        return None


class NormalizationAgent:
    """
    NORMALIZATION AGENT:
    Purpose:
    Sits between company ingestion agents and the existing equipment pipeline.
    All company agents produce raw mapped_rows dicts; the Normalization Agent
    converts them into a consistent list of NormalizedEquipmentRecord objects
    that can be fed directly into the existing import_service.commit_import() flow.

    Responsibilities:
    - Coerce field types (strings, ints, dates)
    - Strip whitespace and handle None/NaN
    - Apply default values for missing non-critical fields
    - Log normalization warnings for flagged or missing data
    - Produce records that match the existing Neobram equipment schema exactly

    NOT responsible for:
    - Parsing company-specific column formats (Company Agents)
    - Lifecycle research (Sage)
    - Alternative discovery (Swap)
    - Risk analysis (Siren)
    - Notifications (Notification Agent)
    """
    name = "Normalization Agent"

    # Category normalization: common raw values → canonical Neobram categories
    CATEGORY_ALIASES: Dict[str, str] = {
        "dcs": "DCS / Controller",
        "plc": "PLC / Automation",
        "hmi": "HMI / Operator Interface",
        "vfd": "Variable Frequency Drive",
        "vsd": "Variable Speed Drive",
        "drive": "Variable Frequency Drive",
        "motor": "Electric Motor",
        "robot": "Industrial Robot",
        "relay": "Protection Relay",
        "sensor": "Field Instrument / Sensor",
        "transmitter": "Field Instrument / Sensor",
        "valve": "Control Valve",
        "switch": "Electrical Switch",
        "transformer": "Power Transformer",
        "servo": "Servo Drive / Motor",
        "inverter": "Variable Frequency Drive",
        "controller": "DCS / Controller",
    }

    @classmethod
    def _normalize_category(cls, raw_category: Optional[str]) -> str:
        if not raw_category:
            return "General Equipment"
        lower = raw_category.lower()
        for keyword, canonical in cls.CATEGORY_ALIASES.items():
            if keyword in lower:
                return canonical
        # Return title-cased version of whatever was provided
        return raw_category.strip().title()

    @classmethod
    def _normalize_manufacturer(cls, raw: Optional[str]) -> str:
        if not raw:
            return "Unknown OEM"
        # Known normalization aliases (avoid duplicates like "ABB Ltd" vs "ABB")
        mfg_map = {
            "honeywell process solutions": "Honeywell",
            "honeywell pmt": "Honeywell",
            "abb ltd": "ABB",
            "abb group": "ABB",
            "schneider electric": "Schneider Electric",
            "schneider": "Schneider Electric",
            "siemens ag": "Siemens",
            "siemens industry": "Siemens",
        }
        cleaned = raw.strip().lower()
        for alias, canonical in mfg_map.items():
            if alias in cleaned:
                return canonical
        return raw.strip()

    @classmethod
    async def normalize(
        cls,
        mapped_rows: List[Dict[str, Any]],
        source_company: str = "UNKNOWN",
    ) -> NormalizationResult:
        """
        Normalize a list of company-agent mapped rows into NormalizedEquipmentRecord objects.

        Args:
            mapped_rows: Raw mapped dicts from a company agent's process_file() output.
            source_company: Company identifier string (e.g. "HONEYWELL", "ABB", "UNKNOWN").

        Returns:
            NormalizationResult with normalized records and processing summary.
        """
        logger.info(f"[{cls.name}] Normalizing {len(mapped_rows)} records from {source_company}")

        records: List[NormalizedEquipmentRecord] = []
        logs: List[str] = [f"Normalization started for {len(mapped_rows)} rows from {source_company}"]
        skipped = 0
        warning_count = 0

        for idx, row in enumerate(mapped_rows):
            warnings: List[str] = []

            # Coerce all string fields
            asset_id = _coerce_str(row.get("asset_id"))
            model = _coerce_str(row.get("model"))
            part_number = _coerce_str(row.get("part_number"))
            serial_number = _coerce_str(row.get("serial_number"))
            raw_category = _coerce_str(row.get("category"))
            plant = _coerce_str(row.get("plant"))
            location = _coerce_str(row.get("location"))
            raw_manufacturer = _coerce_str(row.get("manufacturer"))

            # Warn but do not skip on missing critical fields — Scout will flag duplicates
            if not asset_id:
                warnings.append(f"Row {idx + 1}: asset_id is missing")
            if not model:
                warnings.append(f"Row {idx + 1}: model is missing")

            # Normalize fields
            manufacturer = cls._normalize_manufacturer(raw_manufacturer)
            category = cls._normalize_category(raw_category)
            quantity = _coerce_int(row.get("quantity"), default=1)
            if quantity < 1:
                quantity = 1
                warnings.append(f"Row {idx + 1}: quantity coerced to 1 (invalid value)")

            installation_date = _parse_date(row.get("installation_date"))

            if warnings:
                warning_count += len(warnings)

            record = NormalizedEquipmentRecord(
                manufacturer=manufacturer,
                asset_id=asset_id,
                model=model or "Unknown Model",
                part_number=part_number,
                serial_number=serial_number,
                category=category,
                plant=plant,
                location=location,
                installation_date=installation_date,
                quantity=quantity,
                status="OPERATIONAL",
                source_company=source_company,
                normalization_warnings=warnings,
            )
            records.append(record)

        logs.append(
            f"Normalization completed: {len(records)} records normalized, "
            f"{skipped} skipped, {warning_count} warnings"
        )
        logger.info(logs[-1])

        return NormalizationResult(
            source_company=source_company,
            total_input=len(mapped_rows),
            normalized_count=len(records),
            skipped_count=skipped,
            warning_count=warning_count,
            records=records,
            logs=logs,
        )

    @classmethod
    def to_import_service_format(cls, records: List[NormalizedEquipmentRecord]) -> List[Dict[str, Any]]:
        """
        Convert NormalizedEquipmentRecord list to the format expected by
        import_service.commit_import() valid_items.

        This allows the normalization output to flow directly into the existing
        import pipeline without any changes to import_service.py.
        """
        result = []
        for r in records:
            result.append({
                "row_number": 0,
                "parsed": {
                    "manufacturer": r.manufacturer,
                    "asset_id": r.asset_id,
                    "model": r.model,
                    "part_number": r.part_number,
                    "serial_number": r.serial_number,
                    "category": r.category,
                    "plant": r.plant,
                    "location": r.location,
                    "installation_date": r.installation_date,
                    "quantity": r.quantity,
                    "status": r.status,
                },
                "raw": {},
                "errors": r.normalization_warnings,
                "is_duplicate": False,
            })
        return result


normalization_agent = NormalizationAgent()
