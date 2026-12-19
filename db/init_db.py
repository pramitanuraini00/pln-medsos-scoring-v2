"""Skema database dan data awal."""
import hashlib
from db.database import transaction

DEFAULT_UNITS = [
    "UID S2JB", "UP3 Palembang", "UP3 Jambi", "UP3 Bengkulu",
    "UP3 Lahat", "UP3 Baturaja", "UP3 Muara Bungo", "UP3 Kerinci", "UP3 Curup"
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL,
  nama TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'operator',
  unit_id INTEGER REFERENCES units(id)
);
CREATE TABLE IF NOT EXISTS units (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nama TEXT UNIQUE NOT NULL,
  aktif INTEGER NOT NULL DEFAULT 1,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS contents (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  unit_id INTEGER NOT NULL REFERENCES units(id),
  tanggal TEXT NOT NULL,
  kategori_isu TEXT NOT NULL,
  judul TEXT NOT NULL,
  link TEXT NOT NULL UNIQUE,
  akun TEXT DEFAULT '',
  jenis_akun TEXT NOT NULL,
  platform TEXT NOT NULL,
  kategori_media TEXT NOT NULL,
  skor REAL NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'pending',
  catatan TEXT DEFAULT '',
  created_by TEXT DEFAULT '',
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_contents_date ON contents(tanggal);
CREATE INDEX IF NOT EXISTS idx_contents_unit ON contents(unit_id);
"""

def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def init_db():
    with transaction() as conn:
        conn.executescript(SCHEMA)
        for name in DEFAULT_UNITS:
            conn.execute("INSERT OR IGNORE INTO units(nama) VALUES (?)", (name,))
        admin = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()
        if not admin:
            conn.execute(
                "INSERT INTO users(username,password,nama,role) VALUES(?,?,?,?)",
                ("admin", hash_password("admin123"), "Administrator", "admin")
            )
        operator = conn.execute("SELECT id FROM users WHERE username='operator'").fetchone()
        if not operator:
            conn.execute(
                "INSERT INTO users(username,password,nama,role) VALUES(?,?,?,?)",
                ("operator", hash_password("operator123"), "Operator Medsos", "operator")
            )
        defaults = {"target_per_unit": "6000", "target_total": "54000"}
        for key, value in defaults.items():
            conn.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (key, value))
