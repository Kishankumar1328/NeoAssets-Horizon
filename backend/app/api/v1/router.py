from fastapi import APIRouter
from app.api.v1.agents import router as agents_router
from app.api.v1.alerts import router as alerts_router
from app.api.v1.auth import router as auth_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.equipment import router as equipment_router
from app.api.v1.imports import router as imports_router
from app.api.v1.plants import router as plants_router
from app.api.v1.research import router as research_router
from app.api.v1.settings_api import router as settings_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(dashboard_router)
api_router.include_router(plants_router)
api_router.include_router(equipment_router)
api_router.include_router(imports_router)
api_router.include_router(research_router)
api_router.include_router(agents_router)
api_router.include_router(alerts_router)
api_router.include_router(settings_router)
