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
