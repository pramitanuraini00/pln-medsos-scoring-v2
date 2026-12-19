# File: core/scoring.py
"""Logika perhitungan skor konten media sosial."""
from core.utils import (
 JENIS_FACTOR,
 PLATFORM_FACTOR,
 TIER_SCORES,
 format_angka,
)

DEFAULT_SETTINGS = {
 "target_unit": 6000,
 "target_total": 54000,
 "platform_factor": PLATFORM_FACTOR,
 "jenis_factor": JENIS_FACTOR,
 "tier_score": TIER_SCORES,
}

def load_settings() -> dict:
 """Ambil pengaturan dari DB, lengkapi dengan default."""
 from db import queries as q

 saved = q.get_settings()
 settings = {
 "target_unit": saved.get("target_unit", DEFAULT_SETTINGS["target_unit"]),
 "target_total": saved.get("target_total", DEFAULT_SETTINGS["target_total"]),
 "platform_factor": {**PLATFORM_FACTOR, **saved.get("platform_factor", {})},
 "jenis_factor": {**JENIS_FACTOR, **saved.get("jenis_factor", {})},
 "tier_score": {**TIER_SCORES, **saved.get("tier_score", {})},
 }
 return settings

def save_settings(data: dict):
 from db import queries as q

 q.save_settings({
 "target_unit": int(data["target_unit"]),
 "target_total": int(data["target_total"]),
 "platform_factor": data["platform_factor"],
 "jenis_factor": data["jenis_factor"],
 "tier_score": data["tier_score"],
 })

def tier_score(tier: str, settings: dict | None = None) -> float:
 """Skor dasar dari tier engagement."""
 table = (settings or {}).get("tier_score", TIER_SCORES)
 return float(table.get(tier, 5))

def hitung_skor(tier: str, platform: str, jenis_akun: str,
 settings: dict | None = None) -> float:
 """Skor akhir = skor tier x faktor platform x faktor jenis akun."""
 s = settings or load_settings()
 base = tier_score(tier, s)
 fp = float(s["platform_factor"].get(platform, 1.0))
 fj = float(s["jenis_factor"].get(jenis_akun, 1.0))
 return round(base * fp * fj, 2)

def ringkas(rows: list[dict], settings: dict) -> dict:
 """Ringkas total skor, konten, dan persentase capaian."""
 total_skor = sum(float(r.get("skor") or 0) for r in rows)
 total_konten = len(rows)
 target = float(settings.get("target_total") or 1)
 persen = (total_skor / target * 100) if target else 0.0
 return {
 "total_skor": total_skor,
 "total_konten": total_konten,
 "target": target,
 "persen": persen,
 }

def progres_unit(total_skor: float, settings: dict) -> float:
 """Persentase capaian satu unit terhadap target unit."""
 target = float(settings.get("target_unit") or 1)
 return (float(total_skor) / target * 100) if target else 0.0

def teks_skor(n) -> str:
 return format_angka(n)

# File: core/scoring.py
"""Mesin perhitungan skor konten media sosial."""
from __future__ import annotations

from typing import Any

import pandas as pd

# Faktor per platform (menyesuaikan hasil de-dup kertas kerja)
PLATFORM_FACTOR = {
 "Instagram": 1.0,
 "Facebook": 1.0,
 "Twitter": 0.9,
 "TikTok": 1.2,
 "YouTube": 1.3,
}

# Faktor per jenis akun
AKUN_FACTOR = {
 "Influencer": 1.2,
 "SMR": 1.15,
 "Kampanye": 1.1,
 "Medsos Unit": 1.0,
 "Organik": 1.0,
}

# Tier default: label -> skor dasar
TIER_SCORE = {
 "Instagram Feeds - View/Like ≥100": 5,
 "Instagram Reels - View/Like ≥100": 5,
 "Instagram Reels >5000": 50,
 "Instagram Reels >10000": 100,
 "Instagram Reels >50000": 500,
 "Instagram Reels >100000": 1000,
 "TikTok Views >100": 5,
 "TikTok Views >1000": 15,
 "TikTok Views >5000": 25,
 "TikTok Views >10000": 50,
 "TikTok Views >50000": 150,
 "TikTok Views >100000": 300,
 "YouTube Video >100": 100,
 "YouTube Video >1000": 150,
 "YouTube Video >5000": 500,
 "YouTube Video >10000": 1000,
 "YouTube Short - View/Like ≥100": 5,
 "YouTube Short - View/Like ≥1000": 15,
 "Twitter - View/Like ≥50.000": 50,
 "Twitter - View/Like ≥100.000": 100,
 "Facebook Post Like >50000": 50,
 "Facebook Post Like >100000": 100,
 "Threads - View/Like ≥100": 1,
 "Threads - View/Like ≥1.000": 5,
 "Threads - View/Like ≥5.000": 10,
 "Threads - View/Like ≥10.000": 15,
 "Threads - View/Like ≥50.000": 50,
 "Threads - View/Like ≥100.000": 100,
}

DEFAULT_SETTINGS = {
 "target_per_unit": 6000,
 "target_total": 54000,
}

def load_settings() -> dict[str, Any]:
 """Ambil pengaturan dari DB, fallback ke default."""
 try:
 from db.queries import get_setting

 return {
 "target_per_unit": get_setting("target_per_unit", 6000),
 "target_total": get_setting("target_total", 54000),
 }
 except Exception:
 return dict(DEFAULT_SETTINGS)

def hitung_skor(tier: str, platform: str, jenis_akun: str) -> float:
 """Skor = skor tier x faktor platform x faktor jenis akun."""
 base = TIER_SCORE.get(tier, 5)
 fp = PLATFORM_FACTOR.get(platform, 1.0)
 fa = AKUN_FACTOR.get(jenis_akun, 1.0)
 return round(base * fp * fa, 2)

def hitung_skor_baris(row: dict[str, Any]) -> float:
 """Hitung skor untuk satu baris konten (dict)."""
 tier = row.get("kategori_media") or row.get("tier") or ""
 return hitung_skor(tier, row.get("platform", ""), row.get("jenis_akun", ""))

def ringkas(rows: list[dict[str, Any]], settings: dict[str, Any] | None = None) -> dict[str, Any]:
 """Agregasi sederhana seluruh konten."""
 settings = settings or load_settings()
 total_skor = 0.0
 per_unit: dict[str, float] = {}
 per_platform: dict[str, float] = {}
 per_kategori: dict[str, float] = {}

 for r in rows:
 skor = r.get("skor") or hitung_skor_baris(r)
 total_skor += skor
 per_unit[r.get("unit", "-")] = per_unit.get(r.get("unit", "-"), 0.0) + skor
 per_platform[r.get("platform", "-")] = per_platform.get(r.get("platform", "-"), 0.0) + skor
 per_kategori[r.get("kategori_isu", "-")] = (
 per_kategori.get(r.get("kategori_isu", "-"), 0.0) + skor
 )

 target_total = settings.get("target_total", 54000)
 return {
 "total_konten": len(rows),
 "total_skor": total_skor,
 "target_total": target_total,
 "persen": (total_skor / target_total * 100) if target_total else 0.0,
 "per_unit": per_unit,
 "per_platform": per_platform,
 "per_kategori": per_kategori,
 }

def dataframe_ringkas(rows: list[dict[str, Any]]) -> pd.DataFrame:
 """Ubah list konten menjadi DataFrame siap tampil/ekspor."""
 if not rows:
 return pd.DataFrame(
 columns=["unit", "tanggal", "kategori_isu", "judul", "akun", "platform", "skor"]
 )
 df = pd.DataFrame(rows)
 if "skor" not in df.columns:
 df["skor"] = df.apply(lambda r: hitung_skor_baris(r.to_dict()), axis=1)
 return df
