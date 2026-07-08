"""
Plantlife FastAPI application entrypoint.

Phase 0 skeleton — health checks, OpenAPI docs, and foundation for routers.
Deliberately minimal until core models and services are in place.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import logging
import os
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from rich.console import Console
import structlog

from plantlife.api.v1.routers import (
    debug,
    observations,
    photo_points,
    sites,
    taxa,
    work_events,
    zones,
)
from plantlife.core.config import get_settings

settings = get_settings()

__version__ = "0.1.0"

load_dotenv()
logging.getLogger().setLevel(os.getenv("LOG_LEVEL", "INFO"))
log = structlog.get_logger()
console = Console()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan manager (startup/shutdown hooks)."""
    console.print(f"[bold green]🚀 {settings.service_name} starting[/]")
    yield
    console.print(f"[bold red]⏹️  sound-detection shutting down {app.title}[/]")


app = FastAPI(
    title="Plantlife API",
    description=(
        "Purpose-built restoration tracking system for prairie and savanna renaturalization.\n\n"
        "Botany leads. Field-work-first input. Source of truth for serious, long-term ecological restoration."
    ),
    version=__version__,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS for local dev / future frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8501", "*"],  # tighten later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(debug.router)
app.include_router(observations.router)
app.include_router(photo_points.router)
app.include_router(sites.router)
app.include_router(taxa.router)
app.include_router(work_events.router)
app.include_router(zones.router)


@app.get("/health", tags=["System"], summary="Liveness probe")
async def health() -> dict[str, Any]:
    """Simple liveness check. Returns 200 if the process is running."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": __version__,
        "environment": settings.app_env,
    }


@app.get("/ready", tags=["System"], summary="Readiness probe (future DB checks)")
async def ready() -> JSONResponse:
    """
    Readiness probe.
    Phase 0: always returns 200 (no DB wiring yet).
    Phase 1+: will check Postgres connectivity, Neo4j driver, etc.
    """
    # TODO: implement real readiness checks against postgres and neo4j
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status": "ready",
            "checks": {
                "postgres": "not_yet_implemented",
                "neo4j": "not_yet_implemented",
            },
        },
    )


# TODO Phase 1: include routers
# from plantlife.api.v1 import sites, observations, events, import_obsidian, etc.
# app.include_router(sites.router, prefix="/api/v1/sites", tags=["Sites"])
# etc.


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "plantlife.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.is_development,
        log_level=settings.log_level.lower(),
    )
