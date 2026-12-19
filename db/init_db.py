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
