import io
import uuid
from datetime import date, timedelta
import pandas as pd
import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app
from app.services.lifecycle_service import lifecycle_service


def test_deterministic_urgency_calculation():
    today = date.today()

    # <= 30 days -> CRITICAL
    crit_date = today + timedelta(days=20)
    urgency, days = lifecycle_service.calculate_urgency(end_of_support_date=crit_date)
    assert urgency == "CRITICAL"
    assert days == 20

    # 31-90 days -> HIGH
    high_date = today + timedelta(days=60)
    urgency, days = lifecycle_service.calculate_urgency(end_of_support_date=high_date)
    assert urgency == "HIGH"
    assert days == 60

    # 91-180 days -> MEDIUM
    med_date = today + timedelta(days=120)
    urgency, days = lifecycle_service.calculate_urgency(end_of_support_date=med_date)
    assert urgency == "MEDIUM"
    assert days == 120

    # > 180 days -> LOW
    low_date = today + timedelta(days=365)
    urgency, days = lifecycle_service.calculate_urgency(end_of_support_date=low_date)
    assert urgency == "LOW"
    assert days == 365

    # None -> UNKNOWN
    urgency, days = lifecycle_service.calculate_urgency(end_of_support_date=None)
    assert urgency == "UNKNOWN"
    assert days is None


@pytest.mark.asyncio
async def test_end_to_end_research_and_alert_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        login_res = await ac.post(
            "/api/v1/auth/login",
            json={"email": "admin@neobram.com", "password": "admin123"},
        )
        token = login_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 1. Create a plant
        plant_res = await ac.post(
            "/api/v1/plants",
            headers=headers,
            json={"name": "Testing Petrochemical Unit", "code": f"PLANT-TEST-{uuid.uuid4().hex[:4]}", "location": "Houston, TX"},
        )
        assert plant_res.status_code == 200
        plant_id = plant_res.json()["id"]

        # 2. Create equipment
        unique_asset = f"TEST-C300-{uuid.uuid4().hex[:6]}"
        eq_res = await ac.post(
            "/api/v1/equipment",
            headers=headers,
            json={
                "asset_id": unique_asset,
                "model": "Experion C300 Controller",
                "manufacturer_name": "Honeywell",
                "part_number": "CC-PCNT01",
                "plant_id": plant_id,
                "category": "DCS Controller",
                "quantity": 2,
            },
        )
        assert eq_res.status_code == 200
        equipment_id = eq_res.json()["id"]

        # 3. Trigger Sage AI Research
        research_res = await ac.post(
            f"/api/v1/research/equipment/{equipment_id}",
            headers=headers,
        )
        assert research_res.status_code == 200
        res_data = research_res.json()
        assert res_data["status"] == "COMPLETED"
        assert res_data["product_status"] in ["END_OF_SALE", "END_OF_SUPPORT", "ACTIVE", "OBSOLETE", "UNKNOWN"]

        # 4. Check Equipment 360 view
        eq_detail_res = await ac.get(f"/api/v1/equipment/{equipment_id}", headers=headers)
        assert eq_detail_res.status_code == 200
        eq_detail = eq_detail_res.json()
        assert len(eq_detail["sources"]) >= 1
        assert len(eq_detail["alternatives"]) >= 1
        assert eq_detail["lifecycle"]["confidence"] > 0.5


@pytest.mark.asyncio
async def test_excel_csv_import_workflow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        login_res = await ac.post(
            "/api/v1/auth/login",
            json={"email": "admin@neobram.com", "password": "admin123"},
        )
        token = login_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Prepare sample CSV with unique asset IDs
        tag1 = f"CSV-IMP-{uuid.uuid4().hex[:6]}"
        tag2 = f"CSV-IMP-{uuid.uuid4().hex[:6]}"
        df = pd.DataFrame(
            [
                {"Asset Number": tag1, "OEM": "Siemens", "Equipment Model": "SIMATIC S7-1500", "Part Number": "6ES7515", "Quantity": 5},
                {"Asset Number": tag2, "OEM": "Schneider", "Equipment Model": "Modicon M580", "Part Number": "BMEP5840", "Quantity": 3},
            ]
        )
        csv_bytes = df.to_csv(index=False).encode("utf-8")

        files = {"file": ("honeywell_inventory.csv", csv_bytes, "text/csv")}
        upload_res = await ac.post("/api/v1/imports/upload", headers=headers, files=files)
        assert upload_res.status_code == 200
        upload_data = upload_res.json()
        import_id = upload_data["import_id"]
        assert len(upload_data["headers"]) == 5

        # Preview
        mapping = {
            "asset_id": "Asset Number",
            "manufacturer": "OEM",
            "model": "Equipment Model",
            "part_number": "Part Number",
            "quantity": "Quantity",
        }
        preview_res = await ac.post(
            f"/api/v1/imports/{import_id}/preview",
            headers=headers,
            json={"mapping": mapping},
        )
        assert preview_res.status_code == 200
        preview_data = preview_res.json()
        assert preview_data["valid_rows"] == 2
        assert preview_data["invalid_rows"] == 0

        # Commit
        commit_res = await ac.post(
            f"/api/v1/imports/{import_id}/commit",
            headers=headers,
            json={"mapping": mapping},
        )
        assert commit_res.status_code == 200
        assert commit_res.json()["imported_count"] == 2
