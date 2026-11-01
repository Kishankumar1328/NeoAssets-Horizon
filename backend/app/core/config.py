import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "NEOBRAM API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "neobram-super-secret-production-jwt-key-2026"
    JWT_SECRET: str = "neobram-super-secret-production-jwt-key-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    DATABASE_URL: str = "sqlite:///./neobram.db"
    
    # Lifecycle deterministic threshold configuration (in days)
    CRITICAL_THRESHOLD_DAYS: int = 30
    HIGH_THRESHOLD_DAYS: int = 90
    MEDIUM_THRESHOLD_DAYS: int = 180
    FRESH_DAYS: int = 30
    AGING_DAYS: int = 90
    
    # NVIDIA NIM & AI Settings
    NVIDIA_API_KEY: str = os.getenv("NVIDIA_API_KEY", "")
    NVIDIA_BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    NVIDIA_MODEL: str = "meta/llama-3.3-70b-instruct"
    
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173", "http://127.0.0.1:5173", "*"]

    class Config:
        case_sensitive = True
        env_file = ".env"
        extra = "allow"

settings = Settings()
