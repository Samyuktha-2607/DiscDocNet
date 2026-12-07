"""Database initialization and idempotent SQLite schema migration for DiscDockNet."""

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

from database import Base, SessionLocal, engine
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


def init_database() -> None:
    """Create all SQLite tables, migrate existing tables, and seed reference catalogs."""
    Base.metadata.create_all(bind=engine)
    ensure_schema_migrations(engine)
    db = SessionLocal()
    try:
        seed_reference_data(db)
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
    print("DiscDockNet SQLite database initialized and migrated successfully.")
