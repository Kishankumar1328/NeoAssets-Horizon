import io
import logging
import re
from typing import Any, Dict, List, Optional
import pandas as pd
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class SiemensExtractionResult(BaseModel):
    agent_name: str = "Siemens Data Agent"
    company: str = "SIEMENS"
    file_type: str
    total_rows: int
    headers: List[str]
    mapped_rows: List[Dict[str, Any]]
    missing_fields_summary: Dict[str, int]
    raw_sample: List[Dict[str, Any]] = Field(default_factory=list)


class SiemensDataAgent:
    """
    SIEMENS DATA AGENT:
    Purpose:
    Process Siemens industrial equipment files (CSV & Excel).
    
    Responsibilities:
    - Understand Siemens-specific columns (MLFB Order Number, SIMATIC S7, PCS 7, ET 200SP, SINAMICS, Designation, BMK)
    - Map fields to canonical Neobram schema
    - Validate records
    - Pass normalized data to Normalization Agent
    """
    name = "Siemens Data Agent"

    SIEMENS_COLUMN_MAP = {
        "asset_id": [
            "asset id", "asset_id", "station tag", "equipment tag", "bmk", "plant identifier", 
            "tag name", "device tag", "asset tag", "tag"
        ],
        "model": [
            "model", "designation", "device name", "module type", "siemens model", 
            "product designation", "simatic model", "equipment model", "system component"
        ],
        "part_number": [
            "mlfb", "mlfb number", "order number", "bestellnummer", "catalog number", 
            "article number", "part number", "p/n", "part_num", "item number"
        ],
        "serial_number": [
            "serial number", "serial no", "s/n", "fabr. nr.", "factory serial", "fabrikat nr"
        ],
        "category": [
            "product family", "system type", "family", "automation system", "category", 
            "device group", "equipment type"
        ],
        "plant": [
            "plant", "plant section", "facility", "site", "station", "location"
        ],
        "location": [
            "rack", "slot", "cabinet", "switchgear", "panel", "location code"
        ],
        "installation_date": [
            "commissioning date", "installation date", "install date", "inbetriebnahme"
        ],
        "quantity": [
            "quantity", "qty", "menge", "count"
        ],
    }

    @classmethod
    def match_column(cls, header: str) -> Optional[str]:
        cleaned = re.sub(r"[_\-\s]+", " ", str(header).strip().lower())
        for canonical, synonyms in cls.SIEMENS_COLUMN_MAP.items():
            if cleaned in synonyms or any(s in cleaned for s in synonyms):
                return canonical
        return None

    @classmethod
    async def process_file(cls, content: bytes, filename: str) -> SiemensExtractionResult:
        logger.info(f"[{cls.name}] Ingesting Siemens industrial data file: {filename}")
        file_type = "CSV" if filename.lower().endswith(".csv") else "EXCEL"

        if file_type == "CSV":
            df = pd.read_csv(io.BytesIO(content))
        else:
            df = pd.read_excel(io.BytesIO(content))

        df = df.where(pd.notnull(df), None)
        raw_headers = [str(col).strip() for col in df.columns]
        raw_rows = df.to_dict(orient="records")

        # Determine column mappings
        header_mapping: Dict[str, str] = {}
        for h in raw_headers:
            canonical = cls.match_column(h)
            if canonical and canonical not in header_mapping:
                header_mapping[canonical] = h

        mapped_rows = []
        missing_summary: Dict[str, int] = {"missing_asset_id": 0, "missing_model": 0, "missing_part_number": 0}

        for r in raw_rows:
            parsed = {
                "manufacturer": "Siemens",
                "asset_id": r.get(header_mapping.get("asset_id", "")) if "asset_id" in header_mapping else None,
                "model": r.get(header_mapping.get("model", "")) if "model" in header_mapping else None,
                "part_number": r.get(header_mapping.get("part_number", "")) if "part_number" in header_mapping else None,
                "serial_number": r.get(header_mapping.get("serial_number", "")) if "serial_number" in header_mapping else None,
                "category": r.get(header_mapping.get("category", "")) if "category" in header_mapping else "SIMATIC PLC / Automation",
                "plant": r.get(header_mapping.get("plant", "")) if "plant" in header_mapping else None,
                "location": r.get(header_mapping.get("location", "")) if "location" in header_mapping else None,
                "installation_date": r.get(header_mapping.get("installation_date", "")) if "installation_date" in header_mapping else None,
                "quantity": r.get(header_mapping.get("quantity", 1), 1) if "quantity" in header_mapping else 1,
            }

            # If model is missing but MLFB part number exists (e.g. 6ES7414 -> SIMATIC S7-400), infer model
            if not parsed["model"] and parsed["part_number"]:
                pn_str = str(parsed["part_number"]).upper()
                if "6ES7414" in pn_str or "S7-400" in pn_str:
                    parsed["model"] = "SIMATIC S7-400 CPU 414"
                elif "6ES715" in pn_str or "ET200" in pn_str or "ET 200" in pn_str:
                    parsed["model"] = "SIMATIC ET 200SP Interface Module"
                elif "6ES751" in pn_str or "S7-1500" in pn_str:
                    parsed["model"] = "SIMATIC S7-1500 CPU"
                elif "6ES731" in pn_str or "S7-300" in pn_str:
                    parsed["model"] = "SIMATIC S7-300 CPU"
                else:
                    parsed["model"] = f"Siemens Unit ({pn_str})"

            if not parsed["asset_id"]:
                missing_summary["missing_asset_id"] += 1
            if not parsed["model"]:
                missing_summary["missing_model"] += 1
            if not parsed["part_number"]:
                missing_summary["missing_part_number"] += 1

            mapped_rows.append(parsed)

        return SiemensExtractionResult(
            file_type=file_type,
            total_rows=len(mapped_rows),
            headers=raw_headers,
            mapped_rows=mapped_rows,
            missing_fields_summary=missing_summary,
            raw_sample=raw_rows[:5],
        )


siemens_data_agent = SiemensDataAgent()
