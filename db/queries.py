"""Seluruh operasi database aplikasi."""
import json
from db.database import get_conn, transaction

def get_user(username):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        return dict(row) if row else None

def list_users():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT id,username,nama,role FROM users ORDER BY username"
        ).fetchall()]

def upsert_user(username, password_hash, role, nama, unit_id=None):
    with transaction() as conn:
        conn.execute("""
            INSERT INTO users(username,password,nama,role,unit_id) VALUES(?,?,?,?,?)
            ON CONFLICT(username) DO UPDATE SET password=excluded.password,
            nama=excluded.nama, role=excluded.role, unit_id=excluded.unit_id
        """, (username, password_hash, nama, role, unit_id))

def list_units(only_active=True):
    with get_conn() as conn:
        sql = "SELECT * FROM units"
        if only_active:
            sql += " WHERE aktif=1"
        return [dict(r) for r in conn.execute(sql+" ORDER BY nama").fetchall()]

def add_unit(nama):
    with transaction() as conn:
        conn.execute("INSERT INTO units(nama) VALUES(?)", (nama.strip(),))

def delete_unit(unit_id):
    with transaction() as conn:
        count = conn.execute("SELECT COUNT(*) FROM contents WHERE unit_id=?", (unit_id,)).fetchone()[0]
        if count:
            raise ValueError("Unit masih memiliki konten. Nonaktifkan unit atau pindahkan kontennya terlebih dahulu.")
        conn.execute("DELETE FROM units WHERE id=?", (unit_id,))

def toggle_unit(unit_id, active):
    with transaction() as conn:
        conn.execute("UPDATE units SET aktif=? WHERE id=?", (int(active), unit_id))

def list_contents(unit_id=None, start=None, end=None, status=None):
    sql = """SELECT c.*, u.nama AS unit FROM contents c
             JOIN units u ON u.id=c.unit_id WHERE 1=1"""
    args = []
    if unit_id:
        sql += " AND c.unit_id=?"; args.append(int(unit_id))
    if start:
        sql += " AND c.tanggal>=?"; args.append(str(start))
    if end:
        sql += " AND c.tanggal<=?"; args.append(str(end))
    if status:
        if isinstance(status, (list, tuple)):
            sql += " AND c.status IN (" + ",".join("?" for _ in status) + ")"
            args.extend(status)
        else:
            sql += " AND c.status=?"; args.append(status)
    sql += " ORDER BY c.tanggal DESC,c.id DESC"
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(sql, args).fetchall()]

def add_content(data):
    with transaction() as conn:
        cur = conn.execute("""
            INSERT INTO contents(unit_id,tanggal,kategori_isu,judul,link,akun,jenis_akun,
            platform,kategori_media,skor,status,created_by)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
        """, (data["unit_id"], data["tanggal"], data["kategori_isu"], data["judul"],
              data["link"], data.get("akun",""), data["jenis_akun"], data["platform"],
              data["kategori_media"], data["skor"], data.get("status","pending"),
              data.get("created_by","")))
        return cur.lastrowid

def link_exists(link):
    with get_conn() as conn:
        return conn.execute("SELECT 1 FROM contents WHERE link=?", (link,)).fetchone() is not None

def update_review(content_id, status, note):
    with transaction() as conn:
        conn.execute("UPDATE contents SET status=?,catatan=? WHERE id=?",
                     (status, note, int(content_id)))

def delete_content(content_id):
    with transaction() as conn:
        conn.execute("DELETE FROM contents WHERE id=?", (int(content_id),))

def get_setting(key, default=None):
    with get_conn() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        if not row:
            return default
        try:
            return json.loads(row["value"])
        except Exception:
            return row["value"]

def set_setting(key, value):
    with transaction() as conn:
        conn.execute("""INSERT INTO settings(key,value) VALUES(?,?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value""",
            (key, json.dumps(value) if not isinstance(value, str) else value))

def score_by_unit():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("""
            SELECT u.id,u.nama,COUNT(c.id) jumlah_konten,
            COALESCE(SUM(c.skor),0) total_skor
            FROM units u LEFT JOIN contents c ON c.unit_id=u.id
            GROUP BY u.id,u.nama ORDER BY total_skor DESC
        """).fetchall()]
