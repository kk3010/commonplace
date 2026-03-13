"""Database configuration and session management for Commonplace."""

from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.engine import Engine

from .models import Base

# Anchor paths to project root regardless of working directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATABASE_DIR = BASE_DIR / "data" / "db"
DATABASE_PATH = DATABASE_DIR / "commonplace.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

_engine: Engine | None = None
_SessionLocal: sessionmaker | None = None


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        DATABASE_DIR.mkdir(parents=True, exist_ok=True)
        _engine = create_engine(
            DATABASE_URL,
            echo=False,
            connect_args={"check_same_thread": False}
        )
    return _engine


def get_session_factory() -> sessionmaker:
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=get_engine()
        )
    return _SessionLocal


class DatabaseSession:
    """Context manager for database sessions. Commits on success, rolls back on error."""

    def __enter__(self) -> Session:
        self.db = get_session_factory()()
        return self.db

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.db.rollback()
        else:
            self.db.commit()
        self.db.close()


def init_database() -> None:
    """Create all tables. Safe to call multiple times — won't overwrite existing data."""
    Base.metadata.create_all(bind=get_engine())
    print(f"✓ Database initialised: {DATABASE_PATH}")
    print(f"✓ Tables: {', '.join(Base.metadata.tables.keys())}")


def reset_database() -> None:
    """Drop and recreate all tables. Destroys all data — development only."""
    engine = get_engine()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("✓ Database reset complete")


def get_database_info() -> dict:
    return {
        "path": str(DATABASE_PATH),
        "exists": DATABASE_PATH.exists(),
        "size_bytes": DATABASE_PATH.stat().st_size if DATABASE_PATH.exists() else 0,
        "tables": list(Base.metadata.tables.keys()),
    }


if __name__ == "__main__":
    init_database()
    info = get_database_info()
    print(f"  Path:   {info['path']}")
    print(f"  Size:   {info['size_bytes']} bytes")
    print(f"  Tables: {', '.join(info['tables'])}")