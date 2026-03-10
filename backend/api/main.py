"""
Intelli-Credit Backend — FastAPI Entrypoint
═══════════════════════════════════════════
Constitutional Multi-Agent Credit Brain
16 Agents · 5 Layers · Full Explainability
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from backend.core.config import settings
from backend.core.logging import setup_logging
from backend.api.routes import router as api_router
from backend.api.ws import router as ws_router
from backend.demo import router as demo_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup + shutdown lifecycle."""
    setup_logging()
    logger.info("🚀 Intelli-Credit backend starting up...")
    logger.info(f"   LLM Provider : {settings.LLM_PROVIDER}")
    logger.info(f"   LLM Model    : {settings.LLM_MODEL}")
    logger.info(f"   Log Level    : {settings.LOG_LEVEL}")
    logger.info("   Agents Ready : 16 agents across 5 layers")

    # Ensure data directories exist
    settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    settings.CAM_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    settings.CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)

    yield

    logger.info("👋 Intelli-Credit backend shutting down...")


app = FastAPI(
    title="Intelli-Credit API",
    description=(
        "AI-powered Credit Decisioning Engine. "
        "16 specialized agents across 5 layers for transparent, "
        "explainable corporate credit appraisal."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ─── CORS ────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ─────────────────────────────────────────────────────────────────
app.include_router(api_router, prefix="/api")
app.include_router(demo_router)  # Includes /api/demo prefix automatically
app.include_router(ws_router)


@app.get("/health", tags=["Health"])
async def health_check():
    """Quick health check for monitoring."""
    return {
        "status": "healthy",
        "service": "intelli-credit",
        "version": "1.0.0",
        "agents": 16,
    }
