# File: db/database.py
"""Koneksi database SQLite."""
import sqlite3
from pathlib import Path

DB_DIR = Path(__file__).resolve().parent.parent / "data"
DB_PATH = DB_DIR / "pln_medsos.db"

def get_conn() -> sqlite3.Connection:
 """Buka koneksi SQLite dengan row_factory dict-like."""
 DB_DIR.mkdir(parents=True, exist_ok=True)
 conn = sqlite3.connect(DB_PATH)
 conn.row_factory = sqlite3.Row
 conn.execute("PRAGMA foreign_keys = ON")
 return conn

def rows_to_dicts(rows):
 """Konversi list sqlite3.Row menjadi list dict."""
 return [dict(r) for r in rows]
# File: db/database.py
"""Koneksi SQLite terpusat."""
from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "pln_medsos.db")

def ensure_dir() -> None:
 os.makedirs(DATA_DIR, exist_ok=True)

def get_conn() -> sqlite3.Connection:
 ensure_dir()
 conn = sqlite3.connect(DB_PATH, check_same_thread=False)
 conn.row_factory = sqlite3.Row
 conn.execute("PRAGMA foreign_keys = ON")
 return conn

@contextmanager
def transaction():
 conn = get_conn()
 try:
 yield conn
 conn.commit()
 except Exception:
 conn.rollback()
 raise
 finally:
 conn.close()
