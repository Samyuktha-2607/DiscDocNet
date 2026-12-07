"""Database engine, session factory, and configurable SQLite path setup."""

from __future__ import annotations

import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent


def resolve_db_path(db_path_env: str | None = None) -> Path:
    """Resolve SQLite database path from DISCDOCKNET_DB_PATH or default backend/discdocknet.db."""
    raw = (db_path_env if db_path_env is not None else os.getenv("DISCDOCKNET_DB_PATH", "")).strip()
    if not raw:
        return BASE_DIR / "discdocknet.db"
    candidate = Path(raw).expanduser()
    if not candidate.is_absolute():
        candidate = (BASE_DIR / candidate).resolve()
    return candidate


def create_sqlite_engine(db_path: Path) -> Engine:
    """Create a SQLAlchemy SQLite engine after ensuring parent directory exists."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
    )


DB_PATH = resolve_db_path()
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_sqlite_engine(DB_PATH)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Yield a SQLAlchemy database session and close it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
