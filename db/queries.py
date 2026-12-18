"""Skema, CRUD, validasi URL unik, dan kalkulasi skor."""
from datetime import date, datetime, timezone

import bcrypt
import pandas as pd
from sqlalchemy import (Boolean, Column, Date, DateTime, ForeignKey, Integer, MetaData,
                        String, Table, Text, UniqueConstraint, func, insert, inspect, select, text, update, delete)
from sqlalchemy.exc import IntegrityError

from db.connection import get_engine
from utils.url_validator import detect_platform, normalize_url

UNITS = ["UP3 PALEMBANG", "UP3 JAMBI", "UP3 OGAN ILIR", "UP3 LAHAT", "UP3 MUARA BUNGO",
         "UP3 BENGKULU", "UP3 LUBUK LINGGAU", "UP2D S2JB", "KANTOR INDUK"]
CATEGORIES = ["B1. Grand Theme", "B2. Operational Issue", "B3. Additional Issue"]
PLATFORMS = ["Instagram", "Facebook", "Twitter", "Tiktok", "Youtube"]
ACCOUNT_TYPES = ["Medsos Unit", "Influencer", "SMR"]
DEFAULT_POINTS = {"Instagram": 5, "Facebook": 1, "Twitter": 0, "Tiktok": 5, "Youtube": 25}
DEFAULT_KEYWORDS = {
    CATEGORIES[0]: ["transisi energi", "energi bersih", "net zero", "kendaraan listrik", "SPKLU"],
    CATEGORIES[1]: ["listrik andal", "clean energy day", "PLN Mobile", "pemeliharaan", "gangguan", "migrasi"],
    CATEGORIES[2]: ["tahun baru islam", "selamat", "hari raya", "peringatan", "TJSL"],
}

md = MetaData()
units = Table("units", md,
    Column("id", Integer, primary_key=True),
    Column("name", String(80), unique=True, nullable=False))
profiles = Table("profiles", md,
    Column("id", Integer, primary_key=True),
    Column("username", String(80), unique=True, nullable=False),
    Column("password_hash", String(200), nullable=False),
    Column("role", String(20), nullable=False),
    Column("unit_id", ForeignKey("units.id"), nullable=False))
scoring_rules = Table("scoring_rules", md,
    Column("id", Integer, primary_key=True),
    Column("platform", String(30), nullable=False),
    Column("account_type", String(40), nullable=False),
    Column("category", String(60), nullable=False),
    Column("points", Integer, nullable=False),
    UniqueConstraint("platform", "account_type", "category"))
issue_keywords = Table("issue_keywords", md,
    Column("id", Integer, primary_key=True),
    Column("category", String(60), nullable=False),
    Column("keyword", String(120), nullable=False),
    Column("active", Boolean, nullable=False, default=True),
    UniqueConstraint("category", "keyword"))
posts = Table("social_media_posts", md,
    Column("id", Integer, primary_key=True),
    Column("unit_id", ForeignKey("units.id"), nullable=False),
    Column("rule_id", ForeignKey("scoring_rules.id", ondelete="SET NULL")),
    Column("keyword_id", ForeignKey("issue_keywords.id", ondelete="SET NULL")),
    Column("category", String(60), nullable=False),
    Column("publish_date", Date, nullable=False),
    Column("title", Text, nullable=False),
    Column("url", Text, nullable=False),
    Column("url_key", String(600), unique=True, nullable=False),
    Column("account_name", String(160), nullable=False),
    Column("account_type", String(40), nullable=False),
    Column("platform", String(30), nullable=False),
    Column("score", Integer, nullable=False, default=0),
    Column("sheet_score", Integer),  # skor asli dari kertas kerja, diutamakan jika terisi
    Column("review_status", String(30), nullable=False, default="pending"),
    Column("review_note", Text, default=""),
    Column("link_status", String(40), default="belum_dicek"),
    Column("audit_result", Text, default=""),
    Column("likes", Integer), Column("comments", Integer), Column("views", Integer),
    Column("checked_at", DateTime),
    Column("created_at", DateTime, server_default=func.now()))
post_metrics = Table("post_metrics", md,
    Column("id", Integer, primary_key=True),
    Column("post_id", ForeignKey("social_media_posts.id", ondelete="CASCADE"), nullable=False),
    Column("likes", Integer), Column("comments", Integer), Column("views", Integer),
    Column("captured_at", DateTime, server_default=func.now()))


def init_schema():
    eng = get_engine()
    md.create_all(eng)
    if "sheet_score" not in {x["name"] for x in inspect(eng).get_columns("social_media_posts")}:
        with eng.begin() as c:
            c.execute(text("ALTER TABLE social_media_posts ADD COLUMN sheet_score INTEGER"))
    with eng.begin() as c:
        if not c.scalar(select(func.count()).select_from(units)):
            c.execute(insert(units), [{"name": u} for u in UNITS])
        have = {(r.platform, r.account_type, r.category) for r in c.execute(select(scoring_rules))}
        first_run = not have
        new = [{"platform": p, "account_type": a, "category": k, "points": DEFAULT_POINTS[p]}
               for p in PLATFORMS for a in ACCOUNT_TYPES for k in CATEGORIES
               if (first_run or a == "SMR") and (p, a, k) not in have]
        if new:
            c.execute(insert(scoring_rules), new)
        if not c.scalar(select(func.count()).select_from(issue_keywords)):
            c.execute(insert(issue_keywords), [
                {"category": k, "keyword": w, "active": True}
                for k, ws in DEFAULT_KEYWORDS.items() for w in ws])


def upsert_user(username, password, role, unit_name):
    h = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    with get_engine().begin() as c:
        uid = c.scalar(select(units.c.id).where(units.c.name == unit_name))
        vals = dict(password_hash=h, role=role, unit_id=uid)
        if c.scalar(select(profiles.c.id).where(profiles.c.username == username)):
            c.execute(update(profiles).where(profiles.c.username == username).values(**vals))
        else:
            c.execute(insert(profiles).values(username=username, **vals))


def authenticate(username, password):
    q = (select(profiles, units.c.name.label("unit_name"))
         .join(units).where(profiles.c.username == username))
    with get_engine().connect() as c:
        r = c.execute(q).mappings().first()
    if r and bcrypt.checkpw(password.encode(), r["password_hash"].encode()):
        return {"username": r["username"], "role": r["role"],
                "unit_id": r["unit_id"], "unit_name": r["unit_name"]}
    return None


def unit_map():
    with get_engine().connect() as c:
        return {r.name: r.id for r in c.execute(select(units).order_by(units.c.id))}


def get_rule(platform, account_type, category):
    with get_engine().connect() as c:
        return c.execute(select(scoring_rules).where(
            scoring_rules.c.platform == platform, scoring_rules.c.account_type == account_type,
            scoring_rules.c.category == category)).mappings().first()


def url_exists(url):
    with get_engine().connect() as c:
        return c.scalar(select(posts.c.id).where(posts.c.url_key == normalize_url(url))) is not None


def add_post(unit_id, category, publish_date, title, url, account_name, account_type):
    platform = detect_platform(url)
    if not platform:
        raise ValueError("Domain tautan tidak dikenali")
    if category not in CATEGORIES:
        raise ValueError(f"Kategori tidak valid: {category}")
    if not str(title).strip() or not str(account_name).strip():
        raise ValueError("Judul dan nama akun wajib diisi")
    rule = get_rule(platform, account_type, category)
    if not rule:
        raise ValueError(f"Belum ada aturan skor: {platform} / {account_type} / {category}")
    try:
        with get_engine().begin() as c:
            c.execute(insert(posts).values(
                unit_id=unit_id, rule_id=rule["id"], category=category, publish_date=publish_date,
                title=str(title).strip(), url=url.strip(), url_key=normalize_url(url),
                account_name=str(account_name).strip(), account_type=account_type,
                platform=platform, score=rule["points"]))
    except IntegrityError:
        raise ValueError("Tautan sudah ada di database")
    return rule["points"]


def get_posts(unit_id=None, start: date = None, end: date = None, status=None):
    q = select(posts, units.c.name.label("unit")).join(units).order_by(posts.c.publish_date.desc())
    if unit_id:
        q = q.where(posts.c.unit_id == unit_id)
    if start:
        q = q.where(posts.c.publish_date >= start)
    if end:
        q = q.where(posts.c.publish_date <= end)
    if status:
        q = q.where(posts.c.review_status.in_(status))
    with get_engine().connect() as c:
        df = pd.read_sql(q, c)
    df["publish_date"] = pd.to_datetime(df["publish_date"]).dt.date
    return df


def review_post(post_id, status, category, note):
    with get_engine().begin() as c:
        p = c.execute(select(posts).where(posts.c.id == post_id)).mappings().one()
        rule = c.execute(select(scoring_rules).where(
            scoring_rules.c.platform == p["platform"],
            scoring_rules.c.account_type == p["account_type"],
            scoring_rules.c.category == category)).mappings().first()
        if not rule:
            raise ValueError("Aturan skor untuk kategori ini belum ada")
        c.execute(update(posts).where(posts.c.id == post_id).values(
            review_status=status, category=category, review_note=note or "",
            rule_id=rule["id"],
            score=p["sheet_score"] if p["sheet_score"] is not None else rule["points"]))


def recalculate_scores():
    n = 0
    with get_engine().begin() as c:
        rules = {(r.platform, r.account_type, r.category): r
                 for r in c.execute(select(scoring_rules))}
        for p in c.execute(select(posts)).all():
            r = rules.get((p.platform, p.account_type, p.category))
            if r:
                c.execute(update(posts).where(posts.c.id == p.id)
                          .values(score=p.sheet_score if p.sheet_score is not None else r.points,
                                  rule_id=r.id))
                n += 1
    return n


def get_table(table):
    with get_engine().connect() as c:
        return pd.read_sql(select(table).order_by(table.c.id), c)


def save_table(table, df):
    """Sinkronkan hasil st.data_editor ke tabel (insert, update, delete)."""
    cols = [x.name for x in table.columns if x.name != "id"]
    with get_engine().begin() as c:
        keep = [int(i) for i in df["id"].dropna()]
        c.execute(delete(table).where(table.c.id.not_in(keep)))
        for row in df.to_dict("records"):
            vals = {k: row[k] for k in cols}
            if any(pd.isna(v) or (isinstance(v, str) and not v.strip()) for v in vals.values()):
                raise ValueError("Semua kolom wajib diisi")
            if "points" in vals:
                vals["points"] = int(vals["points"])
            if "active" in vals:
                vals["active"] = bool(vals["active"])
            if pd.isna(row["id"]):
                c.execute(insert(table).values(**vals))
            else:
                c.execute(update(table).where(table.c.id == int(row["id"])).values(**vals))


def keywords_by_category():
    df = get_table(issue_keywords)
    df = df[df["active"].astype(bool)]
    return df.groupby("category")["keyword"].apply(list).to_dict()


def save_check(post_id, res, audit_text):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    vals = dict(link_status=res["status"], audit_result=audit_text, checked_at=now)
    m = {k: res.get(k) for k in ("likes", "comments", "views")}
    vals.update({k: v for k, v in m.items() if v is not None})
    with get_engine().begin() as c:
        c.execute(update(posts).where(posts.c.id == post_id).values(**vals))
        if any(v is not None for v in m.values()):
            c.execute(insert(post_metrics).values(post_id=post_id, captured_at=now, **m))


def import_rows(df, status):
    """Simpan baris dari kertas kerja. Skor mengikuti kolom Score. Tautan ganda dilewati."""
    ids, saved, dup = unit_map(), 0, 0
    with get_engine().begin() as c:
        seen = set(c.scalars(select(posts.c.url_key)))
        for r in df.to_dict("records"):
            key = normalize_url(r["url"])
            if key in seen:
                dup += 1
                continue
            seen.add(key)
            c.execute(insert(posts).values(
                unit_id=ids[r["unit"]], category=r["category"], publish_date=r["publish_date"],
                title=r["title"], url=r["url"], url_key=key, account_name=r["account_name"],
                account_type=r["account_type"], platform=r["platform"], score=int(r["score"]),
                sheet_score=int(r["score"]), review_status=status))
            saved += 1
    return saved, dup


def replace_keywords(by_category):
    rows = [{"category": k, "keyword": w, "active": True} for k, ws in by_category.items() for w in ws]
    with get_engine().begin() as c:
        c.execute(update(posts).values(keyword_id=None))
        c.execute(delete(issue_keywords))
        c.execute(insert(issue_keywords), rows)
