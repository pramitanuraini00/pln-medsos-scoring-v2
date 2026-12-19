PLATFORMS = ["Instagram", "Facebook", "Twitter/X", "TikTok", "YouTube", "Threads"]
JENIS_AKUN = ["Medsos Unit", "Influencer", "SMR", "Kampanye", "Organik"]
KATEGORI_ISU = ["B1. Grand Theme", "B2. Operational Issue", "B3. Additional Issue"]
PLATFORM_FACTOR = {"Instagram":1.0,"Facebook":1.0,"Twitter/X":0.9,"TikTok":1.2,"YouTube":1.3,"Threads":1.0}
JENIS_FACTOR = {"Medsos Unit":1.0,"Influencer":1.2,"SMR":1.15,"Kampanye":1.1,"Organik":1.0}
TIER_SCORES = {
  "Feeds / Post ≥100 interaksi":5, "Reels ≥100 interaksi":5,
  "Reels >5.000 tayangan":50, "Reels >10.000 tayangan":100,
  "Reels >50.000 tayangan":250, "Reels >100.000 tayangan":500,
  "TikTok >5.000 tayangan":10, "TikTok >10.000 tayangan":25,
  "TikTok >50.000 tayangan":75, "TikTok >100.000 tayangan":150,
  "YouTube >100 tayangan":10, "YouTube >1.000 tayangan":25,
  "YouTube >5.000 tayangan":100, "YouTube >10.000 tayangan":200,
  "Twitter/X ≥50.000 interaksi":50, "Twitter/X ≥100.000 interaksi":100,
  "Threads ≥1.000 interaksi":5, "Threads ≥10.000 interaksi":15,
  "Threads ≥50.000 interaksi":50
}
def validasi_konten(data):
    errors=[]
    for key,label in [("judul","Judul"),("link","Link")]:
        if not str(data.get(key,"")).strip(): errors.append(f"{label} wajib diisi.")
    if not str(data.get("link","")).startswith(("http://","https://")):
        errors.append("Link harus diawali http:// atau https://.")
    if not data.get("unit_id"): errors.append("Unit wajib dipilih.")
    return errors
def format_angka(value):
    return f"{float(value):,.0f}".replace(",",".")
