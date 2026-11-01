from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import Base, engine
from app.db.seed import seed_database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("neobram")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing NEOBRAM Database and Base Schemas...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Verifying initial seed data...")
    try:
        await seed_database()
    except Exception as e:
        logger.warning(f"Seed execution notice: {e}")
    yield
    logger.info("Shutting down NEOBRAM backend...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routers
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/")
async def root():
    return {
        "platform": "NEOBRAM",
        "description": "AI-Powered Industrial Equipment Lifecycle Intelligence Platform",
        "version": settings.VERSION,
        "docs": "/docs",
        "api_v1": settings.API_V1_STR,
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "neobram-api"}
