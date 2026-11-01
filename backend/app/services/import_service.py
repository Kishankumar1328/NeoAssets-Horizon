import io
import re
import uuid
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.models import (
    Equipment,
    EquipmentLifecycle,
    Import,
    ImportRow,
    LifecycleStatus,
    Manufacturer,
    Plant,
    UrgencyLevel,
)
from app.services.audit_service import audit_service


CANONICAL_FIELDS = {
    "asset_id": ["asset id", "asset_id", "asset number", "tag number", "tag", "equipment id", "item id", "asset_tag"],
    "manufacturer": ["manufacturer", "oem", "vendor", "make", "brand", "mfg"],
    "model": ["model", "equipment model", "model number", "model no", "device model", "product name"],
    "part_number": ["part number", "part no", "p/n", "part_num", "product number", "item code", "catalog number"],
    "serial_number": ["serial number", "serial no", "s/n", "serial", "serial_num"],
    "plant": ["plant", "facility", "site", "location name", "factory", "plant name"],
    "category": ["category", "type", "equipment type", "device category", "group", "system"],
    "quantity": ["quantity", "qty", "count", "amount"],
    "installation_date": ["installation date", "install date", "installed date", "commission date", "date installed"],
    "location": ["location", "area", "unit", "room", "bay", "cabinet", "rack"],
}


class ImportService:
    @staticmethod
    def detect_mapping(headers: List[str]) -> Dict[str, str]:
        """Auto-match standard fields based on header synonyms"""
        mapping: Dict[str, str] = {}
        cleaned_headers = {h: re.sub(r"[_\-\s]+", " ", str(h).strip().lower()) for h in headers}

        for canonical, synonyms in CANONICAL_FIELDS.items():
            matched_header = None
            for h_orig, h_clean in cleaned_headers.items():
                if h_clean in synonyms or any(syn in h_clean for syn in synonyms):
                    matched_header = h_orig
                    break
            if matched_header:
                mapping[canonical] = matched_header

        return mapping

    @staticmethod
    def parse_file(content: bytes, filename: str) -> Tuple[List[str], List[Dict[str, Any]], str]:
        """Read CSV or Excel into dataframe and extract headers & row dicts"""
        lower_name = filename.lower()
        if lower_name.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
            file_type = "CSV"
        elif lower_name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(content))
            file_type = "EXCEL"
        else:
            raise ValueError("Unsupported file format. Please upload .xlsx, .xls, or .csv")

        # Replace NaN with None
        df = df.where(pd.notnull(df), None)
        headers = [str(col).strip() for col in df.columns]
        rows = df.to_dict(orient="records")
        return headers, rows, file_type

    @staticmethod
    def parse_date(date_val: Any) -> Optional[date]:
        if not date_val:
            return None
        if isinstance(date_val, (datetime, pd.Timestamp)):
            return date_val.date()
        if isinstance(date_val, date):
            return date_val
        try:
            parsed = pd.to_datetime(str(date_val).strip())
            return parsed.date()
        except Exception:
            return None

    @classmethod
    async def validate_rows(
        cls,
        db: AsyncSession,
        organization_id: str,
        rows: List[Dict[str, Any]],
        mapping: Dict[str, str],
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], int]:
        """
        Validate mapped data against database:
        - Required: asset_id, model
        - Check duplicates against existing organization equipment
        """
        # Fetch existing equipment asset_ids and serial_numbers for duplicate detection
        existing_stmt = select(Equipment.asset_id, Equipment.serial_number).where(
            Equipment.organization_id == organization_id
        )
        existing_res = await db.execute(existing_stmt)
        existing_records = existing_res.all()
        existing_asset_ids = {r[0] for r in existing_records if r[0]}
        existing_serials = {r[1] for r in existing_records if r[1]}

        valid_rows = []
        invalid_rows = []
        duplicate_count = 0

        seen_in_batch_asset_ids = set()

        for idx, row in enumerate(rows):
            parsed_item = {}
            errors = []

            for canonical_key, file_header in mapping.items():
                if file_header in row:
                    parsed_item[canonical_key] = row[file_header]

            # Validate required fields
            asset_id = str(parsed_item.get("asset_id", "")).strip() if parsed_item.get("asset_id") else None
            model = str(parsed_item.get("model", "")).strip() if parsed_item.get("model") else None

            if not asset_id:
                errors.append("Asset ID is missing or empty")
            if not model:
                errors.append("Model is missing or empty")

            serial_num = str(parsed_item.get("serial_number", "")).strip() if parsed_item.get("serial_number") else None

            # Duplicate check
            is_duplicate = False
            if asset_id:
                if asset_id in existing_asset_ids or asset_id in seen_in_batch_asset_ids:
                    is_duplicate = True
                else:
                    seen_in_batch_asset_ids.add(asset_id)

            if serial_num and serial_num in existing_serials:
                is_duplicate = True

            if is_duplicate:
                duplicate_count += 1
                errors.append("Duplicate Asset ID or Serial Number detected")

            # Parse quantity
            raw_qty = parsed_item.get("quantity")
            try:
                qty = int(raw_qty) if raw_qty is not None else 1
            except (ValueError, TypeError):
                qty = 1
            parsed_item["quantity"] = qty

            # Parse date
            parsed_item["installation_date"] = cls.parse_date(parsed_item.get("installation_date"))

            row_summary = {
                "row_number": idx + 1,
                "parsed": parsed_item,
                "raw": row,
                "errors": errors,
                "is_duplicate": is_duplicate,
            }

            if errors:
                invalid_rows.append(row_summary)
            else:
                valid_rows.append(row_summary)

        return valid_rows, invalid_rows, duplicate_count

    @classmethod
    async def commit_import(
        cls,
        db: AsyncSession,
        organization_id: str,
        import_id: str,
        valid_items: List[Dict[str, Any]],
        default_plant_id: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> int:
        """Persist valid rows into PostgreSQL/SQLite equipment table with audit logs"""
        created_count = 0
        now = datetime.now(timezone.utc)

        # Cache plants and manufacturers
        plant_stmt = select(Plant).where(Plant.organization_id == organization_id)
        plant_res = await db.execute(plant_stmt)
        plant_dict = {p.name.lower(): p for p in plant_res.scalars().all()}

        mfg_stmt = select(Manufacturer)
        mfg_res = await db.execute(mfg_stmt)
        mfg_dict = {m.normalized_name: m for m in mfg_res.scalars().all()}

        for item in valid_items:
            parsed = item["parsed"]
            mfg_name = str(parsed.get("manufacturer", "Generic OEM")).strip() if parsed.get("manufacturer") else "Generic OEM"
            mfg_norm = mfg_name.lower()

            if mfg_norm not in mfg_dict:
                new_mfg = Manufacturer(
                    id=str(uuid.uuid4()),
                    name=mfg_name,
                    normalized_name=mfg_norm,
                )
                db.add(new_mfg)
                mfg_dict[mfg_norm] = new_mfg
                await db.flush()

            mfg = mfg_dict[mfg_norm]

            # Match Plant
            plant_id = default_plant_id
            plant_name = str(parsed.get("plant", "")).strip().lower() if parsed.get("plant") else None
            if plant_name and plant_name in plant_dict:
                plant_id = plant_dict[plant_name].id

            equipment_id = str(uuid.uuid4())
            new_eq = Equipment(
                id=equipment_id,
                organization_id=organization_id,
                plant_id=plant_id,
                manufacturer_id=mfg.id,
                asset_id=str(parsed.get("asset_id")),
                model=str(parsed.get("model")),
                part_number=str(parsed.get("part_number")) if parsed.get("part_number") else None,
                serial_number=str(parsed.get("serial_number")) if parsed.get("serial_number") else None,
                category=str(parsed.get("category")) if parsed.get("category") else "General Equipment",
                subcategory=str(parsed.get("subcategory")) if parsed.get("subcategory") else None,
                quantity=parsed.get("quantity", 1),
                location=str(parsed.get("location")) if parsed.get("location") else None,
                installation_date=parsed.get("installation_date"),
                status="OPERATIONAL",
                source_import_id=import_id,
                created_at=now,
                updated_at=now,
            )
            db.add(new_eq)

            # Initialize equipment lifecycle record
            new_lifecycle = EquipmentLifecycle(
                id=str(uuid.uuid4()),
                equipment_id=equipment_id,
                product_status=LifecycleStatus.UNKNOWN.value,
                urgency=UrgencyLevel.UNKNOWN.value,
                confidence=0.0,
                created_at=now,
                updated_at=now,
            )
            db.add(new_lifecycle)
            created_count += 1

        # Update import record
        import_stmt = select(Import).where(Import.id == import_id)
        import_res = await db.execute(import_stmt)
        import_job = import_res.scalars().first()
        if import_job:
            import_job.status = "COMPLETED"
            import_job.completed_at = now
            import_job.valid_rows = created_count

        await audit_service.log_action(
            db=db,
            organization_id=organization_id,
            action="EQUIPMENT_IMPORTED",
            entity_type="IMPORT",
            entity_id=import_id,
            user_id=user_id,
            new_value={"imported_count": created_count},
        )

        await db.commit()
        return created_count


import_service = ImportService()
