"""Baca Kertas Kerja Skoring Medsos (.xlsx): 9 sheet unit + kata kunci AGSET."""
import re
from datetime import date, datetime

import pandas as pd
from openpyxl import load_workbook

from db import queries as q

MONTHS = {"januari": 1, "februari": 2, "maret": 3, "april": 4, "mei": 5, "juni": 6, "juli": 7,
          "agustus": 8, "september": 9, "oktober": 10, "november": 11, "desember": 12}


def _clean(v):
    return re.sub(r"\s+", " ", str(v if v is not None else "")).strip()


def _date(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    s = _clean(v).lower()
    for name, n in MONTHS.items():
        s = s.replace(name, f"/{n}/")
    s = re.sub(r"[\s/.-]+", "/", s).strip("/")
    for f in ("%d/%m/%Y", "%Y/%m/%d", "%d/%m/%y"):
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None


def _match(value, options):
    def key(x):
        return re.sub(r"[\W_]+", "", _clean(x).lower())
    return next((o for o in options if key(o) == key(value)), None)


def read_workbook(file):
    wb = load_workbook(file, read_only=True, data_only=True)
    rows, problems = [], []
    for ws in wb.worksheets:
        unit = _match(ws.title, q.UNITS)
        if not unit:
            continue
        cols = None
        for n, raw in enumerate(ws.iter_rows(values_only=True), 1):
            cells = [_clean(c).lower() for c in raw]
            if cols is None:
                if any("link pemberitaan" in c for c in cells):
                    def find(prefix):
                        return next((i for i, c in enumerate(cells) if c.startswith(prefix)), None)
                    cols = {k: find(p) for k, p in {
                        "category": "kategori", "date": "waktu publish", "title": "judul",
                        "url": "link pemberitaan", "account": "username", "type": "jenis akun",
                        "platform": "platform", "score": "score"}.items()}
                    missing = [k for k, i in cols.items() if i is None]
                    if missing:
                        problems.append([unit, n, "kolom tidak ditemukan: " + ", ".join(missing)])
                        break
                continue
            get = {k: (raw[i] if i < len(raw) else None) for k, i in cols.items()}
            url = _clean(get["url"])
            if not url.lower().startswith(("http://", "https://")):
                if url and _clean(get["title"]):
                    problems.append([unit, n, "tautan tidak diawali http"])
                continue
            rec = {"unit": unit, "row": n, "url": url,
                   "category": _match(get["category"], q.CATEGORIES),
                   "publish_date": _date(get["date"]), "title": _clean(get["title"]),
                   "account_name": _clean(get["account"]),
                   "account_type": _match(get["type"], q.ACCOUNT_TYPES),
                   "platform": _match(get["platform"], q.PLATFORMS)}
            try:
                rec["score"] = int(float(get["score"]))
            except (TypeError, ValueError):
                rec["score"] = None
            bad = [k for k, v in rec.items() if v is None or v == ""]
            if bad:
                problems.append([unit, n, "kosong atau tidak dikenali: " + ", ".join(bad)])
            else:
                rows.append(rec)
        if cols is None:
            problems.append([unit, "-", "header 'Link Pemberitaan' tidak ditemukan"])

    keywords = {k: set() for k in q.CATEGORIES}
    agset = next((ws for ws in wb.worksheets if ws.title.strip().upper() == "AGSET"), None)
    if agset:
        for raw in agset.iter_rows(min_col=9, max_col=11, values_only=True):
            for cat, v in zip(q.CATEGORIES, raw):
                w = _clean(v)
                if w and len(w) <= 120 and not re.match(r"(?i)^b\.?\s*[123]", w):
                    keywords[cat].add(w)
    wb.close()
    return (pd.DataFrame(rows), pd.DataFrame(problems, columns=["Unit", "Baris", "Masalah"]).astype(str),
            {k: sorted(v) for k, v in keywords.items()})
