"""SQLite database connection and context-manager helpers."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator

from backend.app.core.config import get_settings


def _resolve_sqlite_path(database_url: str) -> Path:
    """Extract filesystem path from a sqlite:/// URL."""
    prefix = "sqlite:///"
    if database_url.startswith(prefix):
        raw_path = database_url[len(prefix) :]
    else:
        raw_path = database_url
    db_path = Path(raw_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return db_path


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection with foreign keys and dict-like row access enabled."""
    settings = get_settings()
    db_path = _resolve_sqlite_path(settings.database_url)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def db_session() -> Iterator[sqlite3.Connection]:
    """Context manager yielding a SQLite connection that commits or rolls back cleanly."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_db() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency yielding a SQLite connection per request."""
    with db_session() as conn:
        yield conn
