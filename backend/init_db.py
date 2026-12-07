"""Database initialization, schema migration, and startup deployment bootstrap."""

from __future__ import annotations

import os
from typing import Optional

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from bootstrap_db import bootstrap_database, resolve_deployment_export_path
from database import Base, engine
import models  # noqa: F401
from services.seed_data import seed_reference_data

COMPOUND_TARGET_MIGRATION_COLUMNS = (
    ("activity_type", "VARCHAR(32)"),
    ("activity_value", "FLOAT"),
    ("activity_units", "VARCHAR(32)"),
    ("assay_id", "VARCHAR(64)"),
    ("pmid", "VARCHAR(32)"),
    ("source_record_id", "VARCHAR(128)"),
)

COMPOUND_TARGET_MIGRATION_INDEXES = (
    ("ix_compound_targets_activity_type", "activity_type"),
    ("ix_compound_targets_assay_id", "assay_id"),
    ("ix_compound_targets_pmid", "pmid"),
    ("ix_compound_targets_source_record_id", "source_record_id"),
)


def _auto_bootstrap_enabled(override: Optional[bool] = None) -> bool:
    if override is not None:
        return override
    raw = os.getenv("DISCDOCKNET_AUTO_BOOTSTRAP", "true").strip().lower()
    return raw not in {"0", "false", "no", "off"}


def ensure_schema_migrations(target_engine: Engine = engine) -> dict:
    """Apply additive, backward-compatible migrations for existing SQLite databases."""
    added_columns = []
    created_indexes = []

    with target_engine.begin() as conn:
        inspector = inspect(conn)
        if inspector.has_table("compound_targets"):
            existing_cols = {col["name"] for col in inspector.get_columns("compound_targets")}
            for col_name, col_type in COMPOUND_TARGET_MIGRATION_COLUMNS:
                if col_name not in existing_cols:
                    conn.execute(text(f"ALTER TABLE compound_targets ADD COLUMN {col_name} {col_type}"))
                    added_columns.append(col_name)

            existing_indexes = {idx["name"] for idx in inspector.get_indexes("compound_targets")}
            for idx_name, col_name in COMPOUND_TARGET_MIGRATION_INDEXES:
                if idx_name not in existing_indexes:
                    conn.execute(
                        text(f"CREATE INDEX IF NOT EXISTS {idx_name} ON compound_targets ({col_name})")
                    )
                    created_indexes.append(idx_name)

    return {
        "added_columns": added_columns,
        "created_indexes": created_indexes,
    }


def init_database(
    target_engine: Engine = engine,
    auto_bootstrap: Optional[bool] = None,
) -> dict:
    """Create tables, run additive migrations, and idempotently bootstrap research records."""
    Base.metadata.create_all(bind=target_engine)
    ensure_schema_migrations(target_engine)

    if _auto_bootstrap_enabled(auto_bootstrap):
        export_path = resolve_deployment_export_path()
        if export_path.exists():
            return bootstrap_database(target_engine=target_engine, export_path=export_path)

    SessionFactory = sessionmaker(autocommit=False, autoflush=False, bind=target_engine)
    db = SessionFactory()
    try:
        seed_reference_data(db)
    finally:
        db.close()
    return {"mode": "reference_seed_only"}


if __name__ == "__main__":
    summary = init_database()
    print(f"DiscDockNet SQLite database initialized successfully: {summary.get('total_final', 'reference seeded')}.")
