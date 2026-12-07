"""FastAPI application entry point for DiscDockNet."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from init_db import init_database
from routes import assistant, compounds, docking, network, enrichment, system_routes
from services.sdf_parser import RDKIT_AVAILABLE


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

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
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
