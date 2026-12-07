"""FastAPI application entry point for DiscDockNet."""

from __future__ import annotations

from contextlib import asynccontextmanager
import os
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from init_db import init_database
from routes import assistant, compounds, docking, network, enrichment, system_routes
from services.sdf_parser import RDKIT_AVAILABLE

DEFAULT_DEV_CORS_ORIGINS: List[str] = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]


def get_cors_origins() -> List[str]:
    """Combine local development origins with comma-separated CORS_ORIGINS / FRONTEND_URL."""
    origins: List[str] = list(DEFAULT_DEV_CORS_ORIGINS)
    seen = set(origins)

    raw_values = []
    cors_env = os.getenv("CORS_ORIGINS", "")
    if cors_env.strip():
        raw_values.extend(cors_env.split(","))
    frontend_url = os.getenv("FRONTEND_URL", "")
    if frontend_url.strip():
        raw_values.append(frontend_url)

    for item in raw_values:
        cleaned = item.strip().rstrip("/")
        if cleaned and cleaned not in seen:
            origins.append(cleaned)
            seen.add(cleaned)

    return origins


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_database()
    yield


app = FastAPI(
    title="DiscDockNet API",
    description=(
        "REST API for DiscDockNet: Integrated Molecular Docking and Network-Based Analysis "
        "of Nutraceutical Compounds in Intervertebral Disc Degeneration (IVDD)."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

_cors_regex = (os.getenv("CORS_ORIGIN_REGEX") or "").strip() or None

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_origin_regex=_cors_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(compounds.router)
app.include_router(docking.router)
from routes import proteins  # noqa: E402
app.include_router(proteins.router)
app.include_router(network.router)
app.include_router(enrichment.router)
app.include_router(system_routes.router)
app.include_router(assistant.router)


@app.get("/api/health", tags=["System"], summary="Health check endpoint")
def health_check():
    return {
        "status": "ok",
        "service": "DiscDockNet Backend",
        "rdkit_available": RDKIT_AVAILABLE,
    }
