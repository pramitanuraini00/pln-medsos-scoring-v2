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
