import asyncio
from datetime import date, datetime, timedelta, timezone
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal, Base, engine
from app.core.security import get_password_hash
from app.models.models import (
    Alert,
    AlertSeverity,
    AlertStatus,
    Alternative,
    Equipment,
    EquipmentLifecycle,
    LifecycleStatus,
    Manufacturer,
    Organization,
    Plant,
    ResearchResult,
    ResearchSource,
    UrgencyLevel,
    User,
    UserRole,
)


async def seed_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # Check if already seeded
        user_check = await db.execute(select(User).where(User.email == "admin@neobram.com"))
        if user_check.scalars().first():
            print("Database already seeded. Skipping.")
            return

        print("Seeding NEOBRAM platform initial data...")
        now = datetime.now(timezone.utc)

        # 1. Organization
        org = Organization(
            id=str(uuid.uuid4()),
            name="Apex Energy & Petrochemical",
            slug="apex-energy",
            industry="Oil & Gas / Chemical Processing",
            created_at=now,
            updated_at=now,
        )
        db.add(org)
        await db.flush()

        # 2. Admin User
        admin_user = User(
            id=str(uuid.uuid4()),
            organization_id=org.id,
            name="Alexander Vance",
            email="admin@neobram.com",
            hashed_password=get_password_hash("admin123"),
            role=UserRole.ADMIN.value,
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        db.add(admin_user)

        # 3. Plants
        plants_data = [
            {"name": "Texas Gulf Refining Complex", "code": "PLANT-TX-01", "location": "Baytown, Texas", "country": "USA", "industry": "Petrochemical"},
            {"name": "Louisiana Olefins Facility", "code": "PLANT-LA-02", "location": "Baton Rouge, Louisiana", "country": "USA", "industry": "Chemical Manufacturing"},
            {"name": "Rotterdam Specialty Chemicals Site", "code": "PLANT-NL-03", "location": "Port of Rotterdam", "country": "Netherlands", "industry": "Specialty Chemicals"},
        ]
        db_plants = []
        for p in plants_data:
            plant = Plant(
                id=str(uuid.uuid4()),
                organization_id=org.id,
                name=p["name"],
                code=p["code"],
                location=p["location"],
                country=p["country"],
                industry=p["industry"],
                created_at=now,
                updated_at=now,
            )
            db.add(plant)
            db_plants.append(plant)
        await db.flush()

        # 4. Manufacturers
        manufacturers_data = [
            {"name": "Honeywell", "normalized_name": "honeywell", "website": "https://process.honeywell.com"},
            {"name": "Siemens", "normalized_name": "siemens", "website": "https://www.siemens.com"},
            {"name": "Schneider Electric", "normalized_name": "schneider electric", "website": "https://www.se.com"},
            {"name": "Rockwell Automation", "normalized_name": "rockwell automation", "website": "https://www.rockwellautomation.com"},
            {"name": "Emerson", "normalized_name": "emerson", "website": "https://www.emerson.com"},
            {"name": "ABB", "normalized_name": "abb", "website": "https://www.abb.com"},
            {"name": "Yokogawa", "normalized_name": "yokogawa", "website": "https://www.yokogawa.com"},
        ]
        db_mfgs = {}
        for m in manufacturers_data:
            mfg = Manufacturer(
                id=str(uuid.uuid4()),
                name=m["name"],
                normalized_name=m["normalized_name"],
                website=m["website"],
                created_at=now,
                updated_at=now,
            )
            db.add(mfg)
            db_mfgs[m["name"]] = mfg
        await db.flush()

        # 5. Equipment Inventory Seed
        equipment_records = [
            {
                "asset_id": "DCS-CTRL-0104",
                "model": "Experion C300 Controller",
                "mfg": "Honeywell",
                "part_number": "CC-PCNT01",
                "serial_number": "HW-99281-A",
                "category": "DCS Controller",
                "plant": db_plants[0],
                "quantity": 4,
                "location": "Control Rack 04 - Baytown Unit 1",
                "install_date": date(2016, 4, 12),
                "lifecycle": {
                    "product_status": "END_OF_SALE",
                    "end_of_sale_date": date(2023, 12, 31),
                    "end_of_support_date": date(2027, 5, 20),
                    "end_of_service_date": date(2028, 12, 31),
                    "urgency": "LOW",
                    "confidence": 0.94,
                    "summary": "Honeywell Experion C300 Controller is in Phase 3 lifecycle. Active support assured through May 2027.",
                },
                "sources": [
                    {
                        "url": "https://process.honeywell.com/us/en/products/control-and-io/c300-controller-lifecycle-notice",
                        "title": "Honeywell Experion C300 Lifecycle Bulletin",
                        "domain": "process.honeywell.com",
                        "source_type": "LIFECYCLE_NOTICE",
                        "evidence_text": "Hardware CC-PCNT01 reached End of Sale Dec 31, 2023. Support commitment extends to May 20, 2027.",
                        "confidence": 0.96,
                    }
                ],
                "alternatives": [
                    {
                        "mfg": "Honeywell",
                        "product_name": "ControlEdge 900 Controller",
                        "model": "ControlEdge 900",
                        "part_number": "900CP1-0200",
                        "compatibility_status": "DIRECT_REPLACEMENT",
                        "compatibility_score": 0.95,
                        "reason": "Direct migration target with native Experion PKS integration.",
                        "technical_notes": "Identical field I/O wiring pinout with modernized high-speed backplane.",
                    }
                ],
            },
            {
                "asset_id": "PLC-MOD-0419",
                "model": "Modicon Quantum 140CPU67160",
                "mfg": "Schneider Electric",
                "part_number": "140CPU67160",
                "serial_number": "SE-44812-C",
                "category": "Safety & Logic Controller",
                "plant": db_plants[0],
                "quantity": 2,
                "location": "Ethylene Fractionation Unit - Panel B",
                "install_date": date(2011, 8, 19),
                "lifecycle": {
                    "product_status": "OBSOLETE",
                    "end_of_sale_date": date(2018, 12, 31),
                    "end_of_support_date": date(2024, 12, 31),
                    "end_of_service_date": date(2025, 12, 31),
                    "urgency": "CRITICAL",
                    "confidence": 0.97,
                    "summary": "Modicon Quantum PLC is fully obsolete. Official OEM support discontinued. Urgent upgrade required.",
                },
                "sources": [
                    {
                        "url": "https://www.se.com/us/en/product-range/540-modicon-quantum/end-of-life-notice",
                        "title": "Schneider Electric — Modicon Quantum Obsolescence Declaration",
                        "domain": "se.com",
                        "source_type": "LIFECYCLE_NOTICE",
                        "evidence_text": "Full commercial obsolescence reached. Migration to Modicon M580 ePAC mandatory.",
                        "confidence": 0.98,
                    }
                ],
                "alternatives": [
                    {
                        "mfg": "Schneider Electric",
                        "product_name": "Modicon M580 ePAC",
                        "model": "BMEP584040",
                        "part_number": "BMEP584040",
                        "compatibility_status": "DIRECT_REPLACEMENT",
                        "compatibility_score": 0.94,
                        "reason": "Drop-in field wiring adapter cables allow converting Quantum racks to M580 in 4 hours.",
                        "technical_notes": "Requires Unity Pro / EcoStruxure Control Expert V15+.",
                    }
                ],
            },
            {
                "asset_id": "PLC-SIE-0883",
                "model": "SIMATIC S7-300 CPU 315-2 DP",
                "mfg": "Siemens",
                "part_number": "6ES7315-2AH14-0AB0",
                "serial_number": "SIE-88301-B",
                "category": "Process Controller",
                "plant": db_plants[1],
                "quantity": 6,
                "location": "Polymerization Reactor Hall - Cabinet 12",
                "install_date": date(2014, 2, 10),
                "lifecycle": {
                    "product_status": "END_OF_SALE",
                    "end_of_sale_date": date(2023, 10, 1),
                    "end_of_support_date": date.today() + timedelta(days=45),  # 45 days from today -> HIGH urgency
                    "end_of_service_date": date(2033, 10, 1),
                    "urgency": "HIGH",
                    "confidence": 0.96,
                    "summary": "SIMATIC S7-300 phased out. Standard spare part delivery guarantee transitioning to repair-only in 45 days.",
                },
                "sources": [
                    {
                        "url": "https://support.industry.siemens.com/cs/document/109805561/product-phase-out-simatic-s7-300",
                        "title": "Siemens Industry Support — SIMATIC S7-300 Phase-out",
                        "domain": "support.industry.siemens.com",
                        "source_type": "OEM_DOCUMENTATION",
                        "evidence_text": "Phased-out product status effective Oct 1, 2023. Successor line SIMATIC S7-1500 recommended.",
                        "confidence": 0.98,
                    }
                ],
                "alternatives": [
                    {
                        "mfg": "Siemens",
                        "product_name": "SIMATIC S7-1500 Controller",
                        "model": "CPU 1515-2 PN",
                        "part_number": "6ES7515-2AM02-0AB0",
                        "compatibility_status": "DIRECT_REPLACEMENT",
                        "compatibility_score": 0.92,
                        "reason": "Direct technological successor with TIA Portal automated program migration.",
                        "technical_notes": "Includes dual PROFINET interface and integrated web diagnostics.",
                    }
                ],
            },
            {
                "asset_id": "DCS-EMR-0911",
                "model": "DeltaV MQ Controller",
                "mfg": "Emerson",
                "part_number": "VE3008",
                "serial_number": "EMR-77291-K",
                "category": "DCS Controller",
                "plant": db_plants[2],
                "quantity": 8,
                "location": "Olefins Cracker Unit DCS Room",
                "install_date": date(2021, 6, 15),
                "lifecycle": {
                    "product_status": "ACTIVE",
                    "end_of_sale_date": date(2029, 12, 31),
                    "end_of_support_date": date(2034, 12, 31),
                    "end_of_service_date": date(2036, 12, 31),
                    "urgency": "LOW",
                    "confidence": 0.89,
                    "summary": "Emerson DeltaV MQ is in active production lifecycle phase. Fully supported.",
                },
                "sources": [
                    {
                        "url": "https://www.emerson.com/en-us/catalog/deltav-mq-controller-datasheet",
                        "title": "Emerson DeltaV MQ Controller Product Data Sheet",
                        "domain": "emerson.com",
                        "source_type": "DATASHEET",
                        "evidence_text": "DeltaV MQ series is actively manufactured with assured long-term lifecycle roadmap.",
                        "confidence": 0.91,
                    }
                ],
                "alternatives": [],
            },
            {
                "asset_id": "PLC-ROC-0112",
                "model": "ControlLogix 1756-L61",
                "mfg": "Rockwell Automation",
                "part_number": "1756-L61",
                "serial_number": "RA-11029-X",
                "category": "Industrial Controller",
                "plant": db_plants[1],
                "quantity": 3,
                "location": "Louisiana Utilities & Steam Plant",
                "install_date": date(2012, 11, 4),
                "lifecycle": {
                    "product_status": "END_OF_SUPPORT",
                    "end_of_sale_date": date(2020, 4, 30),
                    "end_of_support_date": date.today() - timedelta(days=20),  # expired -> CRITICAL
                    "end_of_service_date": date(2027, 4, 30),
                    "urgency": "CRITICAL",
                    "confidence": 0.94,
                    "summary": "Rockwell Automation 1756-L61 reached End of Support. Migration to 1756-L81E required.",
                },
                "sources": [
                    {
                        "url": "https://www.rockwellautomation.com/en-us/support/product-lifecycle-status/1756-l61.html",
                        "title": "Rockwell Automation 1756-L61 Lifecycle Bulletin",
                        "domain": "rockwellautomation.com",
                        "source_type": "OEM_DOCUMENTATION",
                        "evidence_text": "Product Status: End of Life. Direct replacement is 1756-L81E ControlLogix 5580.",
                        "confidence": 0.95,
                    }
                ],
                "alternatives": [
                    {
                        "mfg": "Rockwell Automation",
                        "product_name": "ControlLogix 5580 Controller",
                        "model": "1756-L81E",
                        "part_number": "1756-L81E",
                        "compatibility_status": "DIRECT_REPLACEMENT",
                        "compatibility_score": 0.97,
                        "reason": "Direct chassis drop-in replacement with 1Gbps Ethernet port and Studio 5000 support.",
                        "technical_notes": "Retains all existing 1756 I/O chassis and module wiring.",
                    }
                ],
            },
        ]

        for item in equipment_records:
            eq_id = str(uuid.uuid4())
            mfg = db_mfgs.get(item["mfg"])
            eq = Equipment(
                id=eq_id,
                organization_id=org.id,
                plant_id=item["plant"].id,
                manufacturer_id=mfg.id if mfg else None,
                asset_id=item["asset_id"],
                model=item["model"],
                part_number=item.get("part_number"),
                serial_number=item.get("serial_number"),
                category=item.get("category"),
                quantity=item.get("quantity", 1),
                location=item.get("location"),
                installation_date=item.get("install_date"),
                status="OPERATIONAL",
                created_at=now,
                updated_at=now,
            )
            db.add(eq)

            # Lifecycle
            lc_info = item["lifecycle"]
            lc = EquipmentLifecycle(
                id=str(uuid.uuid4()),
                equipment_id=eq_id,
                product_status=lc_info["product_status"],
                end_of_sale_date=lc_info.get("end_of_sale_date"),
                end_of_support_date=lc_info.get("end_of_support_date"),
                end_of_service_date=lc_info.get("end_of_service_date"),
                urgency=lc_info["urgency"],
                confidence=lc_info["confidence"],
                last_researched_at=now,
                created_at=now,
                updated_at=now,
            )
            db.add(lc)

            # Result & Sources
            res_id = str(uuid.uuid4())
            res = ResearchResult(
                id=res_id,
                equipment_id=eq_id,
                summary=lc_info["summary"],
                lifecycle_status=lc_info["product_status"],
                confidence=lc_info["confidence"],
                created_at=now,
                updated_at=now,
            )
            db.add(res)

            for s in item.get("sources", []):
                src = ResearchSource(
                    id=str(uuid.uuid4()),
                    research_result_id=res_id,
                    url=s["url"],
                    title=s["title"],
                    domain=s.get("domain"),
                    source_type=s["source_type"],
                    evidence_text=s["evidence_text"],
                    confidence=s["confidence"],
                    retrieved_at=now,
                    created_at=now,
                )
                db.add(src)

            for a in item.get("alternatives", []):
                alt = Alternative(
                    id=str(uuid.uuid4()),
                    equipment_id=eq_id,
                    manufacturer=a["mfg"],
                    product_name=a["product_name"],
                    model=a["model"],
                    part_number=a.get("part_number"),
                    compatibility_status=a["compatibility_status"],
                    compatibility_score=a["compatibility_score"],
                    reason=a["reason"],
                    technical_notes=a.get("technical_notes"),
                    confidence=0.95,
                    created_at=now,
                    updated_at=now,
                )
                db.add(alt)

            # Generate Alert for Critical & High items
            if lc_info["urgency"] == "CRITICAL":
                alert = Alert(
                    id=str(uuid.uuid4()),
                    organization_id=org.id,
                    equipment_id=eq_id,
                    type="LIFECYCLE_ALERT",
                    severity=AlertSeverity.CRITICAL.value,
                    title=f"🚨 Urgent Lifecycle Obsolescence — {item['mfg']} {item['model']}",
                    message=f"End of Support reached for {item['model']} (Asset: {item['asset_id']}) at {item['plant'].name}. Initiate migration immediately.",
                    status=AlertStatus.OPEN.value,
                    trigger_date=now,
                    due_date=lc_info.get("end_of_support_date"),
                    created_at=now,
                    updated_at=now,
                )
                db.add(alert)
            elif lc_info["urgency"] == "HIGH":
                alert = Alert(
                    id=str(uuid.uuid4()),
                    organization_id=org.id,
                    equipment_id=eq_id,
                    type="LIFECYCLE_ALERT",
                    severity=AlertSeverity.HIGH.value,
                    title=f"⚠ Approaching End of Support — {item['mfg']} {item['model']}",
                    message=f"Support deadline approaching in 45 days for {item['model']} at {item['plant'].name}.",
                    status=AlertStatus.OPEN.value,
                    trigger_date=now,
                    due_date=lc_info.get("end_of_support_date"),
                    created_at=now,
                    updated_at=now,
                )
                db.add(alert)

        await db.commit()
        print("Initial database seed completed successfully!")


if __name__ == "__main__":
    asyncio.run(seed_database())
