# File: core/utils.py
"""Konstanta dan helper umum."""

PLATFORMS = ["Instagram", "Facebook", "Twitter", "TikTok", "YouTube"]

JENIS_AKUN = ["Medsos Unit", "Influencer", "SMR"]

KATEGORI = {
 "B1": "B1. Grand Theme",
 "B2": "B2. Operational Issue",
 "B3": "B3. Additional Issue",
}

PLATFORM_FACTOR = {
 "Instagram": 1.0,
 "Facebook": 1.0,
 "Twitter": 0.9,
 "TikTok": 1.2,
 "YouTube": 1.3,
}

JENIS_FACTOR = {
 "Medsos Unit": 1.0,
 "Influencer": 1.2,
 "SMR": 1.1,
}

# Skor dasar per tier engagement (mengacu kertas kerja skoring medsos)
TIER_SCORES = {
 "Feeds - View/Like ≥100": 5,
 "Reels - View/Like ≥100": 5,
 "Reels >5.000": 50,
 "Reels >10.000": 100,
 "Reels >50.000": 250,
 "Reels >100.000": 500,
 "KOL Instagram View >5.000": 10,
 "KOL Instagram View >10.000": 15,
 "KOL Instagram View >50.000": 50,
 "KOL Instagram View >100.000": 100,
 "TikTok Views >5.000": 10,
 "TikTok Views >10.000": 25,
 "TikTok Views >50.000": 75,
 "TikTok Views >100.000": 150,
 "KOL TikTok View >5.000": 50,
 "KOL TikTok View >10.000": 70,
 "Twitter View/Like ≥50.000": 50,
 "Twitter View/Like ≥100.000": 100,
 "Threads View/Like ≥100": 1,
 "Threads View/Like ≥1.000": 5,
 "Homeless Media Reels ≥10.000": 75,
 "Homeless Media Reels ≥50.000": 250,
 "Homeless Media Reels ≥100.000": 500,
}

def tier_options(platform: str | None = None) -> list[str]:
 """Daftar tier; bila platform diberikan, saring yang relevan."""
 if not platform:
 return list(TIER_SCORES.keys())
 key = platform.lower()
 if key == "tiktok":
 prefix = ("tiktok", "kol tiktok")
 elif key in ("twitter", "threads"):
 prefix = ("twitter", "threads")
 elif key == "instagram":
 prefix = ("feeds", "reels", "kol instagram", "homeless")
 else:
 # Facebook & YouTube memakai tier feeds/reels umum
 prefix = ("feeds", "reels")
 filtered = [t for t in TIER_SCORES if t.lower().startswith(prefix)]
 return filtered or list(TIER_SCORES.keys())

def format_angka(n) -> str:
 """Format 12345 -> '12.345'."""
 try:
 return f"{float(n):,.0f}".replace(",", ".")
 except (TypeError, ValueError):
 return "0"
