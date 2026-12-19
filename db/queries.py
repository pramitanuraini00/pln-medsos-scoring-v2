# File: db/queries.py
"""Semua query database aplikasi."""
import json

from db.database import get_conn, rows_to_dicts

SETTINGS_KEY = "app"

# ---------- USERS ----------
def get_user(username: str):
 conn = get_conn()
 row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
 conn.close()
 return dict(row) if row else None

def list_users():
 conn = get_conn()
 rows = rows_to_dicts(conn.execute(
 "SELECT id, username, role, nama FROM users ORDER BY id"
 ).fetchall())
 conn.close()
 return rows

def upsert_user(username, password_hash, role, nama):
 conn = get_conn()
 conn.execute("""
 INSERT INTO users (username, password, role, nama) VALUES (?, ?, ?, ?)
 ON CONFLICT(username) DO UPDATE SET password=excluded.password,
 role=excluded.role, nama=excluded.nama
 """, (username, password_hash, role, nama))
 conn.commit()
 conn.close()

# ---------- UNITS ----------
def list_units(only_active: bool = False):
 conn = get_conn()
 sql = "SELECT * FROM units"
 if only_active:
 sql += " WHERE aktif = 1"
 sql += " ORDER BY nama"
 rows = rows_to_dicts(conn.execute(sql).fetchall())
 conn.close()
 return rows

def add_unit(nama: str, kode: str = ""):
 conn = get_conn()
 conn.execute("INSERT INTO units (nama, kode) VALUES (?, ?)", (nama, kode))
 conn.commit()
 conn.close()

def delete_unit(unit_id: int):
 conn = get_conn()
 conn.execute("DELETE FROM units WHERE id = ?", (unit_id,))
 conn.commit()
 conn.close()

def toggle_unit(unit_id: int, aktif: int):
 conn = get_conn()
 conn.execute("UPDATE units SET aktif = ? WHERE id = ?", (aktif, unit_id))
 conn.commit()
 conn.close()

# ---------- CONTENTS ----------
def add_content(unit_id, tanggal, kategori, judul, link, akun,
 jenis_akun, platform, tier, skor):
 conn = get_conn()
 conn.execute("""
 INSERT INTO contents
 (unit_id, tanggal, kategori, judul, link, akun, jenis_akun, platform, tier, skor)
 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
 """, (unit_id, tanggal, kategori, judul, link, akun,
 jenis_akun, platform, tier, skor))
 conn.commit()
 conn.close()

def link_exists(link: str) -> bool:
 if not link:
 return False
 conn = get_conn()
 row = conn.execute("SELECT 1 FROM contents WHERE link = ? LIMIT 1", (link,)).fetchone()
 conn.close()
 return row is not None

def list_contents(unit_id=None, date_from=None, date_to=None):
 sql = """
 SELECT c.*, u.nama AS unit_nama
 FROM contents c
 JOIN units u ON u.id = c.unit_id
 WHERE 1 = 1
 """
 params = []
 if unit_id:
 sql += " AND c.unit_id = ?"
 params.append(unit_id)
 if date_from:
 sql += " AND c.tanggal >= ?"
 params.append(date_from)
 if date_to:
 sql += " AND c.tanggal <= ?"
 params.append(date_to)
 sql += " ORDER BY c.tanggal DESC, c.id DESC"

 conn = get_conn()
 rows = rows_to_dicts(conn.execute(sql, params).fetchall())
 conn.close()
 return rows

def delete_content(content_id: int):
 conn = get_conn()
 conn.execute("DELETE FROM contents WHERE id = ?", (content_id,))
 conn.commit()
 conn.close()

def score_by_unit():
 conn = get_conn()
 rows = rows_to_dicts(conn.execute("""
 SELECT u.id, u.nama,
 COUNT(c.id) AS jumlah_konten,
 COALESCE(SUM(c.skor), 0) AS total_skor
 FROM units u
 LEFT JOIN contents c ON c.unit_id = u.id
 GROUP BY u.id, u.nama
 ORDER BY total_skor DESC
 """).fetchall())
 conn.close()
 return rows

# ---------- SETTINGS ----------
def get_settings() -> dict:
 conn = get_conn()
 row = conn.execute("SELECT value FROM settings WHERE key = ?",
 (SETTINGS_KEY,)).fetchone()
 conn.close()
 if not row:
 return {}
 try:
 return json.loads(row["value"])
 except (json.JSONDecodeError, TypeError):
 return {}

def save_settings(data: dict):
 conn = get_conn()
 conn.execute("""
 INSERT INTO settings (key, value) VALUES (?, ?)
 ON CONFLICT(key) DO UPDATE SET value = excluded.value
 """, (SETTINGS_KEY, json.dumps(data)))
 conn.commit()
 conn.close()

# File: db/queries.py
"""Semua operasi SQL."""
from __future__ import annotations

from typing import Any

from db.database import get_conn, transaction

# ---------- USERS ----------
def get_user(username: str) -> dict[str, Any] | None:
 conn = get_conn()
 row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
 conn.close()
 return dict(row) if row else None

# ---------- UNITS ----------
def list_units() -> list[str]:
 conn = get_conn()
 rows = conn.execute("SELECT nama FROM units ORDER BY nama").fetchall()
 conn.close()
 return [r["nama"] for r in rows]

def add_unit(nama: str) -> None:
 with transaction() as conn:
 conn.execute("INSERT OR IGNORE INTO units (nama) VALUES (?)", (nama,))

def delete_unit(nama: str) -> None:
 with transaction() as conn:
 conn.execute("DELETE FROM units WHERE nama = ?", (nama,))

# ---------- SETTINGS ----------
def get_setting(key: str, default: Any = None) -> Any:
 conn = get_conn()
 row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
 conn.close()
 if not row:
 return default
 try:
 return float(row["value"]) if "." in row["value"] else int(row["value"])
 except Exception:
 return row["value"]

def set_setting(key: str, value: Any) -> None:
 with transaction() as conn:
 conn.execute(
 "INSERT INTO settings (key, value) VALUES (?,?) "
 "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
 (key, str(value)),
 )

# ---------- CONTENTS ----------
def list_contents(unit: str | None = None, start: str | None = None, end: str | None = None) -> list[dict]:
 sql = "SELECT * FROM contents WHERE 1=1"
 params: list[Any] = []
 if unit:
 sql += " AND unit = ?"
 params.append(unit)
 if start:
 sql += " AND tanggal >= ?"
 params.append(start)
 if end:
 sql += " AND tanggal <= ?"
 params.append(end)
 sql += " ORDER BY tanggal DESC, id DESC"
 conn = get_conn()
 rows = conn.execute(sql, params).fetchall()
 conn.close()
 return [dict(r) for r in rows]

def insert_content(data: dict[str, Any]) -> int:
 with transaction() as conn:
 cur = conn.execute(
 """INSERT INTO contents
 (unit, tanggal, kategori_isu, judul, link, akun, jenis_akun,
 platform, kategori_media, skor, created_by)
 VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
 (
 data["unit"],
 data["tanggal"],
 data["kategori_isu"],
 data["judul"],
 data["link"],
 data.get("akun", ""),
 data.get("jenis_akun", "Medsos Unit"),
 data["platform"],
 data.get("kategori_media", ""),
 data.get("skor", 0),
 data.get("created_by", ""),
 ),
 )
 return cur.lastrowid

def delete_content(cid: int) -> None:
 with transaction() as conn:
 conn.execute("DELETE FROM contents WHERE id = ?", (cid,))
