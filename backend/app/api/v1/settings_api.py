from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.core.config import settings
from app.models.models import User
from app.schemas.schemas import SettingsUpdate

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("")
async def get_settings(current_user: User = Depends(get_current_user)):
    return {
        "critical_threshold_days": settings.CRITICAL_THRESHOLD_DAYS,
        "high_threshold_days": settings.HIGH_THRESHOLD_DAYS,
        "medium_threshold_days": settings.MEDIUM_THRESHOLD_DAYS,
        "fresh_days": settings.FRESH_DAYS,
        "aging_days": settings.AGING_DAYS,
        "llm_provider": settings.LLM_PROVIDER,
        "llm_model": settings.LLM_MODEL,
        "has_llm_api_key": bool(settings.LLM_API_KEY),
    }


@router.post("")
async def update_settings(
    settings_in: SettingsUpdate,
    current_user: User = Depends(get_current_user),
):
    if settings_in.critical_threshold_days is not None:
        settings.CRITICAL_THRESHOLD_DAYS = settings_in.critical_threshold_days
    if settings_in.high_threshold_days is not None:
        settings.HIGH_THRESHOLD_DAYS = settings_in.high_threshold_days
    if settings_in.medium_threshold_days is not None:
        settings.MEDIUM_THRESHOLD_DAYS = settings_in.medium_threshold_days
    if settings_in.fresh_days is not None:
        settings.FRESH_DAYS = settings_in.fresh_days
    if settings_in.aging_days is not None:
        settings.AGING_DAYS = settings_in.aging_days
    if settings_in.llm_provider is not None:
        settings.LLM_PROVIDER = settings_in.llm_provider
    if settings_in.llm_model is not None:
        settings.LLM_MODEL = settings_in.llm_model
    if settings_in.llm_api_key is not None:
        settings.LLM_API_KEY = settings_in.llm_api_key

    return {"status": "success", "message": "Settings updated successfully"}
