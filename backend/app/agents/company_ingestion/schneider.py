import io
import logging
import re
from typing import Any, Dict, List, Optional
import pandas as pd
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class SchneiderExtractionResult(BaseModel):
    agent_name: str = "Schneider Data Agent"
    company: str = "SCHNEIDER ELECTRIC"
    file_type: str
    total_rows: int
    headers: List[str]
    mapped_rows: List[Dict[str, Any]]
    missing_fields_summary: Dict[str, int]
    raw_sample: List[Dict[str, Any]] = Field(default_factory=list)


class SchneiderDataAgent:
    """
    SCHNEIDER DATA AGENT:
    Purpose:
    Process Schneider Electric equipment files (CSV & Excel).
    
    Responsibilities:
    - Understand Schneider-specific data structures (Modicon M580/M340/Quantum, EcoStruxure, Foxboro, Altivar)
    - Map fields (e.g. Catalog Ref, Commercial Ref, Equipment Tag, Product Range)
    - Validate records and detect missing fields
    - Pass normalized data to the Normalization Agent
    """
    name = "Schneider Data Agent"

    SCHNEIDER_COLUMN_MAP = {
        "asset_id": [
            "asset id", "asset_id", "equipment tag", "device id", "tag", "asset tag", 
            "schneider tag", "functional location", "tag number"
        ],
        "model": [
            "model", "product description", "designation", "product name", "commercial reference", 
            "modicon model", "device designation", "equipment model", "range / series"
        ],
        "part_number": [
            "catalog number", "commercial ref", "part number", "reference", "catalog no", 
            "commercial reference (ref)", "product reference", "p/n", "part_num"
        ],
        "serial_number": [
            "serial number", "serial no", "s/n", "traceability id", "manufacturing number"
        ],
        "category": [
            "product line", "product family", "system architecture", "range", "category", 
            "group", "device type", "equipment type"
        ],
        "plant": [
            "plant", "site", "installation area", "facility", "plant section", "location"
        ],
        "location": [
            "cabinet", "panel", "rack / slot", "cubicle", "bay", "room"
        ],
        "installation_date": [
            "installation date", "commissioning date", "install date", "date installed"
        ],
        "quantity": [
            "quantity", "qty", "count"
        ],
    }

    @classmethod
    def match_column(cls, header: str) -> Optional[str]:
        cleaned = re.sub(r"[_\-\s]+", " ", str(header).strip().lower())
        for canonical, synonyms in cls.SCHNEIDER_COLUMN_MAP.items():
            if cleaned in synonyms or any(s in cleaned for s in synonyms):
                return canonical
        return None

    @classmethod
    async def process_file(cls, content: bytes, filename: str) -> SchneiderExtractionResult:
        logger.info(f"[{cls.name}] Ingesting Schneider Electric data file: {filename}")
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
                "manufacturer": "Schneider Electric",
                "asset_id": r.get(header_mapping.get("asset_id", "")) if "asset_id" in header_mapping else None,
                "model": r.get(header_mapping.get("model", "")) if "model" in header_mapping else None,
                "part_number": r.get(header_mapping.get("part_number", "")) if "part_number" in header_mapping else None,
                "serial_number": r.get(header_mapping.get("serial_number", "")) if "serial_number" in header_mapping else None,
                "category": r.get(header_mapping.get("category", "")) if "category" in header_mapping else "Modicon PLC / Automation",
                "plant": r.get(header_mapping.get("plant", "")) if "plant" in header_mapping else None,
                "location": r.get(header_mapping.get("location", "")) if "location" in header_mapping else None,
                "installation_date": r.get(header_mapping.get("installation_date", "")) if "installation_date" in header_mapping else None,
                "quantity": r.get(header_mapping.get("quantity", 1), 1) if "quantity" in header_mapping else 1,
            }

            # If model is missing but part number exists (e.g. BMEP582040 -> Modicon M580), infer model
            if not parsed["model"] and parsed["part_number"]:
                pn_str = str(parsed["part_number"]).upper()
                if "BMEP" in pn_str or "M580" in pn_str:
                    parsed["model"] = "Modicon M580 Processor"
                elif "BMX" in pn_str or "M340" in pn_str:
                    parsed["model"] = "Modicon M340 Processor"
                elif "140" in pn_str or "QUANTUM" in pn_str:
                    parsed["model"] = "Modicon Quantum PLC"
                else:
                    parsed["model"] = f"Schneider Unit ({pn_str})"

            if not parsed["asset_id"]:
                missing_summary["missing_asset_id"] += 1
            if not parsed["model"]:
                missing_summary["missing_model"] += 1
            if not parsed["part_number"]:
                missing_summary["missing_part_number"] += 1

            mapped_rows.append(parsed)

        return SchneiderExtractionResult(
            file_type=file_type,
            total_rows=len(mapped_rows),
            headers=raw_headers,
            mapped_rows=mapped_rows,
            missing_fields_summary=missing_summary,
            raw_sample=raw_rows[:5],
        )


schneider_data_agent = SchneiderDataAgent()
