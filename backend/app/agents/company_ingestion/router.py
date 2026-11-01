import logging
import re
from typing import Any, Dict, List, Optional, Union

from app.agents.company_ingestion.honeywell import (
    HoneywellExcelAgent,
    HoneywellExtractionResult,
    honeywell_excel_agent,
)
from app.agents.company_ingestion.schneider import (
    SchneiderDataAgent,
    SchneiderExtractionResult,
    schneider_data_agent,
)
from app.agents.company_ingestion.siemens import (
    SiemensDataAgent,
    SiemensExtractionResult,
    siemens_data_agent,
)
from app.agents.company_ingestion.abb import (
    ABBDataAgent,
    ABBExtractionResult,
    abb_data_agent,
)
from app.agents.company_ingestion.universal import (
    UniversalImportAgent,
    UniversalExtractionResult,
    universal_import_agent,
)

logger = logging.getLogger(__name__)

# Union type for all extraction results
CompanyExtractionResult = Union[
    HoneywellExtractionResult,
    SchneiderExtractionResult,
    SiemensExtractionResult,
    ABBExtractionResult,
    UniversalExtractionResult,
]


# Company fingerprints: filename keywords and known column signatures.
# Order matters — more specific fingerprints should come first.
COMPANY_FINGERPRINTS = {
    "HONEYWELL": {
        "filename_keywords": ["honeywell", "hw_", "_hw_", "experion", "tdc3000", "c300", "fsc", "series_c"],
        "column_keywords": ["hw asset id", "module p/n", "honeywell p/n", "experion", "tdc", "c300", "series c"],
        "agent": honeywell_excel_agent,
    },
    "SCHNEIDER": {
        "filename_keywords": ["schneider", "se_", "_se_", "modicon", "ecostruxure", "foxboro", "quantum", "altivar"],
        "column_keywords": ["commercial ref", "commercial reference", "catalog ref", "modicon", "foxboro", "bmep", "bmx"],
        "agent": schneider_data_agent,
    },
    "SIEMENS": {
        "filename_keywords": ["siemens", "simatic", "pcs7", "pcs 7", "s7_", "et200", "sinumerik", "sinamics"],
        "column_keywords": ["mlfb", "bestellnummer", "simatic", "bmk", "fabr. nr", "inbetriebnahme", "menge"],
        "agent": siemens_data_agent,
    },
    "ABB": {
        "filename_keywords": ["abb", "abb_", "_abb_", "acs880", "acs580", "ac500", "irb_", "advant"],
        "column_keywords": ["abb asset no", "order code", "mrid", "drive type", "abb order code", "func loc"],
        "agent": abb_data_agent,
    },
}


def _detect_company(filename: str, headers: List[str]) -> Optional[str]:
    """
    Detect company from filename keywords and column header signatures.
    Returns company key string or None if no match.
    """
    filename_lower = filename.lower()
    headers_lower = [re.sub(r"[_\-\s]+", " ", h.strip().lower()) for h in headers]

    for company, fp in COMPANY_FINGERPRINTS.items():
        # Check filename
        for kw in fp["filename_keywords"]:
            if kw in filename_lower:
                logger.info(f"[CompanyRouter] Matched {company} via filename keyword '{kw}'")
                return company

        # Check column headers
        for kw in fp["column_keywords"]:
            for h in headers_lower:
                if kw in h:
                    logger.info(f"[CompanyRouter] Matched {company} via column keyword '{kw}' in header '{h}'")
                    return company

    return None


class CompanyAgentRouter:
    """
    COMPANY AGENT ROUTER:
    Purpose:
    Accept a raw file and select the appropriate company-specific ingestion agent.

    Routing Logic:
    1. Check filename for company keywords (honeywell, schneider, siemens, abb, etc.)
    2. If no filename match, inspect column headers for company-specific signatures
    3. If no match → fall back to UniversalImportAgent

    Extensibility:
    To add a new company agent (e.g. Rockwell), add an entry to COMPANY_FINGERPRINTS
    in router.py. No changes required to Scout, Sage, Swap, Siren, or the frontend.
    """
    name = "Company Agent Router"

    @classmethod
    async def route_and_process(
        cls,
        content: bytes,
        filename: str,
        accepted_mappings: Optional[Dict[str, Any]] = None,
    ) -> CompanyExtractionResult:
        """
        Route file to the correct company ingestion agent and return extraction result.

        Args:
            content: Raw file bytes.
            filename: Original filename.
            accepted_mappings: Optional user-confirmed field mappings for Universal agent.

        Returns:
            CompanyExtractionResult from the selected agent.
        """
        # Quick header sniff to aid detection
        import io, pandas as pd
        try:
            if filename.lower().endswith(".csv"):
                df = pd.read_csv(io.BytesIO(content), nrows=0)
            else:
                df = pd.read_excel(io.BytesIO(content), nrows=0)
            headers = [str(c).strip() for c in df.columns]
        except Exception:
            headers = []

        company = _detect_company(filename, headers)

        if company == "HONEYWELL":
            logger.info(f"[CompanyRouter] → Routing to HoneywellExcelAgent")
            return await honeywell_excel_agent.process_file(content, filename)

        elif company == "SCHNEIDER":
            logger.info(f"[CompanyRouter] → Routing to SchneiderDataAgent")
            return await schneider_data_agent.process_file(content, filename)

        elif company == "SIEMENS":
            logger.info(f"[CompanyRouter] → Routing to SiemensDataAgent")
            return await siemens_data_agent.process_file(content, filename)

        elif company == "ABB":
            logger.info(f"[CompanyRouter] → Routing to ABBDataAgent")
            return await abb_data_agent.process_file(content, filename)

        else:
            logger.info(f"[CompanyRouter] → No company matched, routing to UniversalImportAgent")
            return await universal_import_agent.process_file(
                content, filename, accepted_mappings=accepted_mappings
            )

    @classmethod
    def detect_company_name(cls, filename: str, headers: List[str]) -> str:
        """Public helper — returns detected company name or 'UNKNOWN'."""
        return _detect_company(filename, headers) or "UNKNOWN"


company_agent_router = CompanyAgentRouter()
