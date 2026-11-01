import io
import logging
import re
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class HoneywellExtractionResult(BaseModel):
    agent_name: str = "Honeywell Excel Agent"
    company: str = "HONEYWELL"
    detected_sheet: str
    total_rows: int
    headers: List[str]
    mapped_rows: List[Dict[str, Any]]
    missing_fields_summary: Dict[str, int]
    raw_sample: List[Dict[str, Any]] = Field(default_factory=list)


class HoneywellExcelAgent:
    """
    HONEYWELL EXCEL AGENT:
    Purpose:
    Process Honeywell equipment Excel workbooks (.xlsx / .xls).
    
    Responsibilities:
    - Read Excel workbook and inspect worksheets (Experion, TDC3000, Series C, Controllers, etc.)
    - Understand Honeywell-specific columns (e.g. C300, Series C I/O, FSC, Plant Unit, Module P/N)
    - Map Honeywell columns to canonical Neobram equipment fields
    - Validate rows and detect missing attributes
    - Pass raw normalized structures to the Normalization Agent
    """
    name = "Honeywell Excel Agent"

    # Known Honeywell column naming patterns
    HONEYWELL_COLUMN_MAP = {
        "asset_id": [
            "asset id", "asset_id", "asset tag", "tag number", "tag no", "loop tag", 
            "equipment tag", "item tag", "hw asset id", "tag"
        ],
        "model": [
            "model", "controller model", "module model", "device model", "hardware model", 
            "product model", "experion model", "tdc model", "model number", "equipment model"
        ],
        "part_number": [
            "part number", "part no", "p/n", "honeywell p/n", "assembly p/n", "module p/n", 
            "order code", "catalog number", "part_num", "material number"
        ],
        "serial_number": [
            "serial number", "serial no", "s/n", "factory s/n", "hw serial", "serial"
        ],
        "category": [
            "category", "system type", "product family", "series", "module type", 
            "dcs family", "hardware type", "equipment type"
        ],
        "plant": [
            "plant", "plant site", "facility", "unit", "site name", "refinery unit", "location"
        ],
        "location": [
            "cabinet", "rack", "slot", "node", "area", "cabinet / rack", "location name"
        ],
        "installation_date": [
            "commission date", "install date", "installation date", "commissioning date", "date installed"
        ],
        "quantity": [
            "quantity", "qty", "count"
        ],
    }

    @classmethod
    def match_column(cls, header: str) -> Optional[str]:
        cleaned = re.sub(r"[_\-\s]+", " ", str(header).strip().lower())
        for canonical, synonyms in cls.HONEYWELL_COLUMN_MAP.items():
            if cleaned in synonyms or any(s in cleaned for s in synonyms):
                return canonical
        return None

    @classmethod
    async def process_file(cls, content: bytes, filename: str) -> HoneywellExtractionResult:
        logger.info(f"[{cls.name}] Ingesting Honeywell Excel workbook: {filename}")
        excel_file = io.BytesIO(content)
        
        # Read Excel workbook sheets
        xl = pd.ExcelFile(excel_file)
        sheet_names = xl.sheet_names
        
        # Priority sheet search: look for typical DCS sheets or use first
        preferred_sheets = ["experion", "c300", "series c", "tdc3000", "equipment", "hardware", "assets"]
        selected_sheet = sheet_names[0]
        for s in sheet_names:
            if any(p in s.lower() for p in preferred_sheets):
                selected_sheet = s
                break

        df = pd.read_excel(excel_file, sheet_name=selected_sheet)
        df = df.where(pd.notnull(df), None)
        
        raw_headers = [str(col).strip() for col in df.columns]
        raw_rows = df.to_dict(orient="records")

        # Determine column mappings
        header_mapping: Dict[str, str] = {} # canonical -> raw header
        for h in raw_headers:
            canonical = cls.match_column(h)
            if canonical and canonical not in header_mapping:
                header_mapping[canonical] = h

        # Map and parse rows
        mapped_rows = []
        missing_summary: Dict[str, int] = {"missing_asset_id": 0, "missing_model": 0, "missing_part_number": 0}

        for r in raw_rows:
            parsed = {
                "manufacturer": "Honeywell",
                "asset_id": r.get(header_mapping.get("asset_id", "")) if "asset_id" in header_mapping else None,
                "model": r.get(header_mapping.get("model", "")) if "model" in header_mapping else None,
                "part_number": r.get(header_mapping.get("part_number", "")) if "part_number" in header_mapping else None,
                "serial_number": r.get(header_mapping.get("serial_number", "")) if "serial_number" in header_mapping else None,
                "category": r.get(header_mapping.get("category", "")) if "category" in header_mapping else "Honeywell DCS / Controller",
                "plant": r.get(header_mapping.get("plant", "")) if "plant" in header_mapping else None,
                "location": r.get(header_mapping.get("location", "")) if "location" in header_mapping else None,
                "installation_date": r.get(header_mapping.get("installation_date", "")) if "installation_date" in header_mapping else None,
                "quantity": r.get(header_mapping.get("quantity", 1), 1) if "quantity" in header_mapping else 1,
            }

            # If model is missing but part number exists (e.g. CC-PCNT01 -> Experion C300), infer Honeywell model
            if not parsed["model"] and parsed["part_number"]:
                pn_str = str(parsed["part_number"]).upper()
                if "CC-PCNT" in pn_str or "C300" in pn_str:
                    parsed["model"] = "Experion C300 Controller"
                elif "TC-FPD" in pn_str or "C200" in pn_str:
                    parsed["model"] = "Experion C200 Controller"
                elif "MC-PDI" in pn_str or "MC-PDO" in pn_str:
                    parsed["model"] = "Series C Digital I/O Module"
                else:
                    parsed["model"] = f"Honeywell Unit ({pn_str})"

            if not parsed["asset_id"]:
                missing_summary["missing_asset_id"] += 1
            if not parsed["model"]:
                missing_summary["missing_model"] += 1
            if not parsed["part_number"]:
                missing_summary["missing_part_number"] += 1

            mapped_rows.append(parsed)

        return HoneywellExtractionResult(
            detected_sheet=selected_sheet,
            total_rows=len(mapped_rows),
            headers=raw_headers,
            mapped_rows=mapped_rows,
            missing_fields_summary=missing_summary,
            raw_sample=raw_rows[:5],
        )


honeywell_excel_agent = HoneywellExcelAgent()
