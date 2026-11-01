import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_health_and_root():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

        root_res = await ac.get("/")
        assert root_res.status_code == 200
        assert root_res.json()["platform"] == "NEOBRAM"


@pytest.mark.asyncio
async def test_auth_login():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        login_res = await ac.post(
            "/api/v1/auth/login",
            json={"email": "admin@neobram.com", "password": "admin123"},
        )
        assert login_res.status_code == 200
        data = login_res.json()
        assert "access_token" in data
        assert data["user"]["email"] == "admin@neobram.com"

        token = data["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Test dashboard summary
        dash_res = await ac.get("/api/v1/dashboard/summary", headers=headers)
        assert dash_res.status_code == 200
        dash_data = dash_res.json()
        assert dash_data["plants"] >= 1
        assert dash_data["equipment"] >= 1

        # Test plants
        plants_res = await ac.get("/api/v1/plants", headers=headers)
        assert plants_res.status_code == 200
        assert len(plants_res.json()) >= 1

        # Test equipment list
        eq_res = await ac.get("/api/v1/equipment", headers=headers)
        assert eq_res.status_code == 200
        assert len(eq_res.json()) >= 1
