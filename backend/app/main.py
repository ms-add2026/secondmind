from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.core.database import init_db
from backend.app.api.health import router as health_router
from backend.app.api.brains import router as brains_router
from backend.app.api.ingest import router as ingest_router
from backend.app.api.retrieval import router as retrieval_router

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title="SecondMind",
        description="Agentic AI knowledge intelligence platform.",
        version="1.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def on_startup():
        logger.info("Initialising database…")
        init_db()
        logger.info("Database ready.")

    app.include_router(health_router)
    app.include_router(brains_router, prefix="/api/v1")
    app.include_router(ingest_router, prefix="/api/v1")
    app.include_router(retrieval_router, prefix="/api/v1")

    return app


app = create_app()
