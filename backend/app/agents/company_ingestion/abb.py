import io
import logging
import re
from typing import Any, Dict, List, Optional
import pandas as pd
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class ABBExtractionResult(BaseModel):
    agent_name: str = "ABB Data Agent"
    company: str = "ABB"
    file_type: str
    total_rows: int
    headers: List[str]
    mapped_rows: List[Dict[str, Any]]
    missing_fields_summary: Dict[str, int]
    raw_sample: List[Dict[str, Any]] = Field(default_factory=list)


class ABBDataAgent:
    """
    ABB DATA AGENT:
    Purpose:
    Process ABB industrial equipment files (CSV & Excel).

    Responsibilities:
    - Detect ABB-specific columns (TAG ID, Order Code, Drive Type, ABB Asset No,
      Functional Location, MRID, Short Description, Product Hierarchy)
    - Map ABB fields to canonical Neobram equipment schema
    - Validate records and detect missing fields
    - Infer model names from ABB order code prefixes (ACS880, ACS580, ACS355,
      IRB robot series, PLC AC500, RET transformer series)
    - Pass normalized data to the Normalization Agent

    NOT responsible for:
    - Lifecycle research (Sage)
    - Alternative discovery (Swap)
    - Risk analysis (Siren)
    - Notifications (Notification Agent)
    """
    name = "ABB Data Agent"

    # Canonical → list of known ABB column name synonyms
    ABB_COLUMN_MAP = {
        "asset_id": [
            "tag id", "tag", "asset id", "asset_id", "asset no", "abb asset no",
            "functional location", "func loc", "equipment tag", "device tag",
            "object id", "plant asset no", "floc", "position id",
        ],
        "model": [
            "model", "drive type", "product name", "product description", "short description",
            "abb model", "device name", "drive series", "product type", "robot model",
            "equipment description", "product hierarchy",
        ],
        "part_number": [
            "order code", "catalog number", "catalog no", "part number", "part no",
            "p/n", "ordering code", "article number", "type designation", "mlfb",
            "abb order code", "product code", "item number",
        ],
        "serial_number": [
            "serial number", "serial no", "s/n", "serial", "mrid", "factory serial",
            "manufacturing number", "barcode",
        ],
        "category": [
            "product family", "product group", "product hierarchy", "category",
            "device group", "drive category", "equipment class", "system type",
        ],
        "plant": [
            "plant", "site", "facility", "plant section", "installation area",
            "location", "plant code",
        ],
        "location": [
            "cabinet", "panel", "rack", "bay", "room", "switchgear", "cubicle",
            "area code", "location code",
        ],
        "installation_date": [
            "installation date", "commissioning date", "install date",
            "date installed", "start up date",
        ],
        "quantity": [
            "quantity", "qty", "count", "amount",
        ],
    }

    @classmethod
    def match_column(cls, header: str) -> Optional[str]:
        """Fuzzy match a raw column header to a canonical Neobram field."""
        cleaned = re.sub(r"[_\-\s]+", " ", str(header).strip().lower())
        for canonical, synonyms in cls.ABB_COLUMN_MAP.items():
            if cleaned in synonyms or any(s in cleaned for s in synonyms):
                return canonical
        return None

    @classmethod
    def _infer_model_from_order_code(cls, order_code: str) -> str:
        """Infer ABB product model name from order code prefix patterns."""
        pn = order_code.upper()
        if pn.startswith("ACS880") or "ACS880" in pn:
            return "ABB ACS880 Industrial Drive"
        if pn.startswith("ACS580") or "ACS580" in pn:
            return "ABB ACS580 General Purpose Drive"
        if pn.startswith("ACS355") or "ACS355" in pn:
            return "ABB ACS355 Machinery Drive"
        if pn.startswith("ACS550") or "ACS550" in pn:
            return "ABB ACS550 HVAC Drive"
        if pn.startswith("ACS310") or "ACS310" in pn:
            return "ABB ACS310 Pump/Fan Drive"
        if pn.startswith("IRB") or "ROBOT" in pn:
            return f"ABB IRB Robot Series ({pn})"
        if pn.startswith("PM5") or "AC500" in pn:
            return "ABB PLC AC500 Processor"
        if pn.startswith("RET") or "TRANSFORMER" in pn:
            return f"ABB RET Series Transformer Unit ({pn})"
        if pn.startswith("REL") or pn.startswith("REF"):
            return f"ABB Protection Relay ({pn})"
        return f"ABB Unit ({pn})"

    @classmethod
    async def process_file(cls, content: bytes, filename: str) -> ABBExtractionResult:
        logger.info(f"[{cls.name}] Ingesting ABB industrial data file: {filename}")
        file_type = "CSV" if filename.lower().endswith(".csv") else "EXCEL"

        if file_type == "CSV":
            df = pd.read_csv(io.BytesIO(content))
        else:
            # For Excel, try to find the most relevant sheet
            xl = pd.ExcelFile(io.BytesIO(content))
            preferred = ["equipment", "assets", "drives", "motors", "robots", "plcs", "hardware"]
            selected_sheet = xl.sheet_names[0]
            for s in xl.sheet_names:
                if any(p in s.lower() for p in preferred):
                    selected_sheet = s
                    break
            df = pd.read_excel(io.BytesIO(content), sheet_name=selected_sheet)

        df = df.where(pd.notnull(df), None)
        raw_headers = [str(col).strip() for col in df.columns]
        raw_rows = df.to_dict(orient="records")

        # Build column mapping: canonical → raw header
        header_mapping: Dict[str, str] = {}
        for h in raw_headers:
            canonical = cls.match_column(h)
            if canonical and canonical not in header_mapping:
                header_mapping[canonical] = h

        mapped_rows = []
        missing_summary: Dict[str, int] = {
            "missing_asset_id": 0,
            "missing_model": 0,
            "missing_part_number": 0,
        }

        for r in raw_rows:
            parsed: Dict[str, Any] = {
                "manufacturer": "ABB",
                "asset_id": r.get(header_mapping["asset_id"]) if "asset_id" in header_mapping else None,
                "model": r.get(header_mapping["model"]) if "model" in header_mapping else None,
                "part_number": r.get(header_mapping["part_number"]) if "part_number" in header_mapping else None,
                "serial_number": r.get(header_mapping["serial_number"]) if "serial_number" in header_mapping else None,
                "category": r.get(header_mapping["category"]) if "category" in header_mapping else "ABB Industrial Equipment",
                "plant": r.get(header_mapping["plant"]) if "plant" in header_mapping else None,
                "location": r.get(header_mapping["location"]) if "location" in header_mapping else None,
                "installation_date": r.get(header_mapping["installation_date"]) if "installation_date" in header_mapping else None,
                "quantity": r.get(header_mapping["quantity"], 1) if "quantity" in header_mapping else 1,
            }

            # Infer model from order code when model column not present
            if not parsed["model"] and parsed["part_number"]:
                parsed["model"] = cls._infer_model_from_order_code(str(parsed["part_number"]))

            # Count missing critical fields
            if not parsed["asset_id"]:
                missing_summary["missing_asset_id"] += 1
            if not parsed["model"]:
                missing_summary["missing_model"] += 1
            if not parsed["part_number"]:
                missing_summary["missing_part_number"] += 1

            mapped_rows.append(parsed)

        return ABBExtractionResult(
            file_type=file_type,
            total_rows=len(mapped_rows),
            headers=raw_headers,
            mapped_rows=mapped_rows,
            missing_fields_summary=missing_summary,
            raw_sample=raw_rows[:5],
        )


abb_data_agent = ABBDataAgent()
