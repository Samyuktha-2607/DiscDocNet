"""Database initialization script for DiscDockNet."""

from database import Base, SessionLocal, engine
import models  # noqa: F401
from services.seed_data import seed_reference_data


def init_database() -> None:
    """Create all SQLite tables and populate reference compounds and IVDD proteins."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_reference_data(db)
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
    print("DiscDockNet SQLite database initialized successfully.")
