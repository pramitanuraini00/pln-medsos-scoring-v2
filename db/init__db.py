"""Skema tabel dan seed data awal."""
import hashlib

from db.database import get_conn

DEFAULT_UNITS = [
 ("UID S2JB", "UID"),
 ("UP3 Palembang", "UP3-PLM"),
 ("UP3 Jambi", "UP3-JMB"),
 ("UP3 Bengkulu", "UP3-BKL"),
 ("UP3 Lahat", "UP3-LHT"),
 ("UP3 Baturaja", "UP3-BTA"),
 ("UP3 Muara Bungo", "UP3-MBG"),
 ("UP3 Kerinci", "UP3-KRC"),
 ("UP3 Curup", "UP3-CRP"),
]

DEFAULT_USERS = [
 ("admin", "admin123", "admin", "Administrator"),
 ("operator", "operator123", "operator", "Operator Medsos"),
]

def _hash(pw: str) -> str:
 return hashlib.sha256(pw.encode("utf-8")).hexdigest()

def init_db() -> None:
 """Buat tabel bila belum ada, lalu seed data awal."""
 conn = get_conn()
 cur = conn.cursor()

 cur.execute("""
 CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 username TEXT UNIQUE NOT NULL,
 password TEXT NOT NULL,
 role TEXT NOT NULL DEFAULT 'operator',
 nama TEXT
 )
 """)

 cur.execute("""
 CREATE TABLE IF NOT EXISTS units (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 nama TEXT UNIQUE NOT NULL,
 kode TEXT,
 aktif INTEGER NOT NULL DEFAULT 1
 )
 """)

 cur.execute("""
 CREATE TABLE IF NOT EXISTS contents (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 unit_id INTEGER NOT NULL REFERENCES units(id) ON DELETE CASCADE,
 tanggal TEXT NOT NULL,
 kategori TEXT NOT NULL,
 judul TEXT,
 link TEXT,
 akun TEXT,
 jenis_akun TEXT NOT NULL,
 platform TEXT NOT NULL,
 tier TEXT NOT NULL,
 skor REAL NOT NULL DEFAULT 0,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP
 )
 """)

 cur.execute("""
 CREATE TABLE IF NOT EXISTS settings (
 key TEXT PRIMARY KEY,
 value TEXT NOT NULL
 )
 """)

 cur.execute("CREATE INDEX IF NOT EXISTS idx_contents_unit ON contents(unit_id)")
 cur.execute("CREATE INDEX IF NOT EXISTS idx_contents_tgl ON contents(tanggal)")

 if cur.execute("SELECT COUNT(*) FROM units").fetchone()[0] == 0:
 cur.executemany("INSERT INTO units (nama, kode) VALUES (?, ?)", DEFAULT_UNITS)

 if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
 cur.executemany(
 "INSERT INTO users (username, password, role, nama) VALUES (?, ?, ?, ?)",
 [(u, _hash(p), r, n) for u, p, r, n in DEFAULT_USERS],
 )

 conn.commit()
 conn.close()

# File: db/init_db.py
"""Skema tabel + seed awal."""
from __future__ import annotations

from db.database import transaction
from core.utils import UNIT_DEFAULT

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 username TEXT UNIQUE NOT NULL,
 password TEXT NOT NULL,
 nama TEXT NOT NULL,
 role TEXT NOT NULL DEFAULT 'user'
);

CREATE TABLE IF NOT EXISTS units (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 nama TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS contents (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 unit TEXT NOT NULL,
 tanggal TEXT NOT NULL,
 kategori_isu TEXT NOT NULL,
 judul TEXT NOT NULL,
 link TEXT NOT NULL,
 akun TEXT,
 jenis_akun TEXT,
 platform TEXT NOT NULL,
 kategori_media TEXT,
 skor REAL DEFAULT 0,
 created_by TEXT,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS settings (
 key TEXT PRIMARY KEY,
 value TEXT
);
"""

def _hash(pw: str) -> str:
 import hashlib

 return hashlib.sha256(pw.encode()).hexdigest()

def init_db() -> None:
 with transaction() as conn:
 conn.executescript(SCHEMA)

 # seed user
 for u, pw, nama, role in [
 ("admin", "admin123", "Administrator", "admin"),
 ("operator", "operator123", "Operator S2JB", "user"),
 ]:
 conn.execute(
 "INSERT OR IGNORE INTO users (username, password, nama, role) VALUES (?,?,?,?)",
 (u, _hash(pw), nama, role),
 )

 # seed unit
 for unit in UNIT_DEFAULT:
 conn.execute("INSERT OR IGNORE INTO units (nama) VALUES (?)", (unit,))

 # seed settings
 for k, v in [("target_per_unit", "6000"), ("target_total", "54000")]:
 conn.execute(
 "INSERT OR IGNORE INTO settings (key, value) VALUES (?,?)", (k, v)
 )
