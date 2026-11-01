import io
import logging
import re
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


# The canonical Neobram equipment fields and all known synonyms.
# Reuses the same synonym library as import_service.CANONICAL_FIELDS but
# is extended here with broader coverage so unknown company formats can be
# auto-detected without a dedicated company agent.
UNIVERSAL_FIELD_SYNONYMS: Dict[str, List[str]] = {
    "asset_id": [
        "asset id", "asset_id", "asset number", "asset no", "tag number", "tag no",
        "tag", "equipment id", "item id", "asset tag", "device id", "position",
        "loop tag", "instrument tag", "functional location", "floc", "object id",
        "plant asset", "equipment number", "asset ref",
    ],
    "manufacturer": [
        "manufacturer", "oem", "vendor", "make", "brand", "mfg", "supplier",
        "manufacturer name", "maker", "produced by",
    ],
    "model": [
        "model", "equipment model", "model number", "model no", "device model",
        "product name", "product description", "product model", "designation",
        "type", "hw model", "type designation", "article type",
    ],
    "part_number": [
        "part number", "part no", "p/n", "part_num", "product number",
        "item code", "catalog number", "catalog no", "order code", "ordering code",
        "article number", "reference", "catalog ref", "mlfb", "assembly p/n",
        "commercial ref", "item number",
    ],
    "serial_number": [
        "serial number", "serial no", "s/n", "serial", "serial_num",
        "factory serial", "manufacturing number", "barcode", "mrid",
    ],
    "plant": [
        "plant", "facility", "site", "location name", "factory", "plant name",
        "plant section", "installation area", "site name",
    ],
    "category": [
        "category", "type", "equipment type", "device category", "group",
        "system", "product family", "product group", "product hierarchy",
        "device group", "equipment class",
    ],
    "quantity": [
        "quantity", "qty", "count", "amount", "menge",
    ],
    "installation_date": [
        "installation date", "install date", "installed date", "commission date",
        "commissioning date", "date installed", "start up date",
    ],
    "location": [
        "location", "area", "unit", "room", "bay", "cabinet", "rack",
        "slot", "panel", "cubicle", "switchgear",
    ],
}

# Fields that are critical — missing them will be flagged with LOW confidence
CRITICAL_FIELDS = {"asset_id", "model"}

# Confidence threshold below which a mapping is flagged as uncertain
CONFIDENCE_THRESHOLD = 0.7


class FieldMappingSuggestion(BaseModel):
    canonical_field: str
    raw_header: str
    confidence: float  # 0.0–1.0
    match_reason: str  # "exact", "contains", "partial"
    is_critical: bool
    flagged: bool  # True if confidence < threshold


class UniversalExtractionResult(BaseModel):
    agent_name: str = "Universal Import Agent"
    company: str = "UNKNOWN"
    file_type: str
    total_rows: int
    headers: List[str]
    suggested_mappings: List[FieldMappingSuggestion]
    unmapped_columns: List[str]
    mapped_rows: List[Dict[str, Any]]
    missing_fields_summary: Dict[str, int]
    low_confidence_fields: List[str]  # Fields where agent is uncertain
    raw_sample: List[Dict[str, Any]] = Field(default_factory=list)


class UniversalImportAgent:
    """
    UNIVERSAL IMPORT AGENT:
    Purpose:
    Fallback ingestion agent for companies without a dedicated agent.
    Handles any CSV or Excel file by analyzing column structure and suggesting
    field mappings without silently guessing critical fields.

    Responsibilities:
    - Analyze Excel/CSV column structure
    - Detect likely equipment columns using fuzzy synonym matching
    - Assign confidence score to each suggested mapping
    - FLAG low-confidence mappings (do NOT silently guess critical fields)
    - Allow the user to review/edit mappings (via API response)
    - Validate final mappings
    - Pass normalized records to the Normalization Agent

    NOT responsible for:
    - Lifecycle research (Sage)
    - Alternative discovery (Swap)
    - Risk analysis (Siren)
    - Notifications (Notification Agent)

    Example mapping suggestions returned:
        Device ID   → asset_id    (confidence: 0.95, exact match)
        OEM         → manufacturer (confidence: 0.90, exact match)
        Part No     → part_number  (confidence: 0.85, contains)
        Site        → plant        (confidence: 0.75, partial)
        Description → model        (confidence: 0.45, partial) [FLAGGED]
    """
    name = "Universal Import Agent"

    @classmethod
    def _score_header(cls, header: str) -> Tuple[Optional[str], float, str]:
        """
        Return (canonical_field, confidence, reason) for the best match.
        Returns (None, 0.0, "") if no match found.
        """
        cleaned = re.sub(r"[_\-\s]+", " ", str(header).strip().lower())

        best_canonical: Optional[str] = None
        best_confidence = 0.0
        best_reason = ""

        for canonical, synonyms in UNIVERSAL_FIELD_SYNONYMS.items():
            # Exact match → highest confidence
            if cleaned in synonyms:
                return canonical, 0.97, "exact"

            # Contains full synonym
            for syn in synonyms:
                if syn in cleaned:
                    score = min(0.90, 0.5 + len(syn) / max(len(cleaned), 1))
                    if score > best_confidence:
                        best_canonical = canonical
                        best_confidence = score
                        best_reason = "contains"

            # Partial word overlap
            cleaned_words = set(cleaned.split())
            for syn in synonyms:
                syn_words = set(syn.split())
                overlap = len(cleaned_words & syn_words)
                if overlap > 0:
                    score = 0.4 + 0.2 * overlap / max(len(syn_words), 1)
                    if score > best_confidence:
                        best_canonical = canonical
                        best_confidence = score
                        best_reason = "partial"

        return best_canonical, best_confidence, best_reason

    @classmethod
    async def process_file(
        cls,
        content: bytes,
        filename: str,
        accepted_mappings: Optional[Dict[str, str]] = None,
    ) -> UniversalExtractionResult:
        """
        Process an unknown company's file.

        Args:
            content: Raw file bytes.
            filename: Original filename (used to detect file type).
            accepted_mappings: Optional user-confirmed mapping override
                               (canonical → raw_header). When provided,
                               these override agent suggestions and rows
                               are mapped using the confirmed mappings.
        """
        logger.info(f"[{cls.name}] Ingesting unknown company file: {filename}")
        file_type = "CSV" if filename.lower().endswith(".csv") else "EXCEL"

        if file_type == "CSV":
            df = pd.read_csv(io.BytesIO(content))
        else:
            xl = pd.ExcelFile(io.BytesIO(content))
            preferred = ["equipment", "assets", "hardware", "inventory", "data", "export"]
            selected_sheet = xl.sheet_names[0]
            for s in xl.sheet_names:
                if any(p in s.lower() for p in preferred):
                    selected_sheet = s
                    break
            df = pd.read_excel(io.BytesIO(content), sheet_name=selected_sheet)

        df = df.where(pd.notnull(df), None)
        raw_headers = [str(col).strip() for col in df.columns]
        raw_rows = df.to_dict(orient="records")

        # Build suggestions for each column
        suggestions: List[FieldMappingSuggestion] = []
        used_canonicals: set = set()
        unmapped: List[str] = []

        # Use accepted_mappings if provided, otherwise run auto-detection
        if accepted_mappings:
            # Build confirmed header_mapping from accepted mappings
            header_mapping: Dict[str, str] = accepted_mappings  # canonical → raw_header
            for canonical, raw_h in accepted_mappings.items():
                suggestions.append(FieldMappingSuggestion(
                    canonical_field=canonical,
                    raw_header=raw_h,
                    confidence=1.0,
                    match_reason="user_confirmed",
                    is_critical=canonical in CRITICAL_FIELDS,
                    flagged=False,
                ))
            for h in raw_headers:
                if h not in accepted_mappings.values():
                    unmapped.append(h)
        else:
            header_mapping = {}
            for h in raw_headers:
                canonical, confidence, reason = cls._score_header(h)
                if canonical and canonical not in used_canonicals:
                    used_canonicals.add(canonical)
                    header_mapping[canonical] = h
                    suggestion = FieldMappingSuggestion(
                        canonical_field=canonical,
                        raw_header=h,
                        confidence=round(confidence, 2),
                        match_reason=reason,
                        is_critical=canonical in CRITICAL_FIELDS,
                        flagged=confidence < CONFIDENCE_THRESHOLD,
                    )
                    suggestions.append(suggestion)
                else:
                    unmapped.append(h)

        # Identify low-confidence fields
        low_confidence_fields = [
            s.canonical_field for s in suggestions
            if s.flagged and s.match_reason != "user_confirmed"
        ]

        # Map and parse rows
        mapped_rows = []
        missing_summary: Dict[str, int] = {
            "missing_asset_id": 0,
            "missing_model": 0,
            "missing_part_number": 0,
        }

        for r in raw_rows:
            parsed: Dict[str, Any] = {
                "manufacturer": r.get(header_mapping.get("manufacturer", ""), "Unknown OEM") or "Unknown OEM",
                "asset_id": r.get(header_mapping["asset_id"]) if "asset_id" in header_mapping else None,
                "model": r.get(header_mapping["model"]) if "model" in header_mapping else None,
                "part_number": r.get(header_mapping.get("part_number", "")) if "part_number" in header_mapping else None,
                "serial_number": r.get(header_mapping.get("serial_number", "")) if "serial_number" in header_mapping else None,
                "category": r.get(header_mapping.get("category", "")) if "category" in header_mapping else "General Equipment",
                "plant": r.get(header_mapping.get("plant", "")) if "plant" in header_mapping else None,
                "location": r.get(header_mapping.get("location", "")) if "location" in header_mapping else None,
                "installation_date": r.get(header_mapping.get("installation_date", "")) if "installation_date" in header_mapping else None,
                "quantity": r.get(header_mapping.get("quantity", ""), 1) if "quantity" in header_mapping else 1,
            }

            if not parsed["asset_id"]:
                missing_summary["missing_asset_id"] += 1
            if not parsed["model"]:
                missing_summary["missing_model"] += 1
            if not parsed["part_number"]:
                missing_summary["missing_part_number"] += 1

            mapped_rows.append(parsed)

        logger.info(
            f"[{cls.name}] Detected {len(suggestions)} field mappings, "
            f"{len(unmapped)} unmapped columns, "
            f"{len(low_confidence_fields)} low-confidence fields"
        )

        return UniversalExtractionResult(
            file_type=file_type,
            total_rows=len(mapped_rows),
            headers=raw_headers,
            suggested_mappings=suggestions,
            unmapped_columns=unmapped,
            mapped_rows=mapped_rows,
            missing_fields_summary=missing_summary,
            low_confidence_fields=low_confidence_fields,
            raw_sample=raw_rows[:5],
        )


universal_import_agent = UniversalImportAgent()
