"""SQLite database connection and initialization manager."""

import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager
from core.config import settings

DB_DIR = settings.data_dir
DB_PATH = DB_DIR / "salamander.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def get_db_path() -> Path:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    return DB_PATH


def init_db(db_file: Path = None) -> None:
    """Initialize database schema from schema.sql."""
    target_path = db_file or get_db_path()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    with sqlite3.connect(target_path) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        conn.executescript(schema_sql)
        conn.commit()


@contextmanager
def get_connection(db_file: Path = None):
    """Context manager for thread-safe SQLite connection."""
    target_path = db_file or get_db_path()
    if not target_path.exists():
        init_db(target_path)
        
    conn = sqlite3.connect(target_path, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
