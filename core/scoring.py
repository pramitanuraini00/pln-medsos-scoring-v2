from core.utils import PLATFORM_FACTOR, JENIS_FACTOR, TIER_SCORES
from db import queries as q

def load_settings():
    return {
        "target_per_unit": int(q.get_setting("target_per_unit",6000)),
        "target_total": int(q.get_setting("target_total",54000)),
        "platform_factor": q.get_setting("platform_factor", PLATFORM_FACTOR),
        "jenis_factor": q.get_setting("jenis_factor", JENIS_FACTOR),
        "tier_score": q.get_setting("tier_score", TIER_SCORES)
    }

def hitung_skor(tier, platform, jenis_akun, settings=None):
    s=settings or load_settings()
    base=float(s["tier_score"].get(tier,5))
    return round(base*float(s["platform_factor"].get(platform,1))*float(s["jenis_factor"].get(jenis_akun,1)),2)

def ringkas(rows, settings=None):
    s=settings or load_settings()
    approved=[r for r in rows if r.get("status","valid")=="valid"]
    total=sum(float(r.get("skor") or 0) for r in approved)
    per_unit={}
    per_platform={}
    for r in approved:
        per_unit[r.get("unit","-")]=per_unit.get(r.get("unit","-"),0)+float(r.get("skor") or 0)
        per_platform[r.get("platform","-")]=per_platform.get(r.get("platform","-"),0)+float(r.get("skor") or 0)
    target=s["target_total"]
    return {"total_skor":total,"total_konten":len(approved),"target_total":target,
            "persen":total/target*100 if target else 0,"per_unit":per_unit,"per_platform":per_platform}
