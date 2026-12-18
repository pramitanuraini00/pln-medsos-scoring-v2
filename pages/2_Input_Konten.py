from datetime import date

import pandas as pd
import streamlit as st

from db import queries as q
from utils.url_validator import detect_platform, normalize_url

user = st.session_state.user
units = q.unit_map()
if user["role"] == "admin_induk":
    unit_name = st.selectbox("Unit", list(units))
else:
    unit_name = user["unit_name"]
    st.info(f"Unit: {unit_name}")
unit_id = units[unit_name]

one, bulk, mine = st.tabs(["Input tunggal", "Unggah CSV", "Data unit"])
with one:
    url = st.text_input("Tempel URL postingan").strip()
    c1, c2 = st.columns(2)
    category = c1.selectbox("Kategori", q.CATEGORIES)
    acct_type = c2.selectbox("Jenis akun", q.ACCOUNT_TYPES)
    account = c1.text_input("Username / nama akun")
    pub = c2.date_input("Waktu publish", date.today(), max_value=date.today())
    title = st.text_area("Judul pemberitaan / caption")
    ok = False
    if url:
        platform = detect_platform(url)
        if not platform:
            st.error("Tautan bukan dari Instagram, Facebook, Twitter/X, TikTok, atau YouTube.")
        elif q.url_exists(url):
            st.error("Tautan ini sudah pernah dilaporkan.")
        else:
            rule = q.get_rule(platform, acct_type, category)
            if rule:
                a, b = st.columns(2)
                a.metric("Platform terdeteksi", platform, border=True)
                b.metric("Pratinjau poin", rule["points"], border=True)
                ok = True
            else:
                st.warning("Belum ada aturan skor untuk kombinasi ini.")
    if st.button("Simpan", type="primary", disabled=not ok):
        try:
            pts = q.add_post(unit_id, category, pub, title, url, account, acct_type)
            st.success(f"Tersimpan. {pts} poin, menunggu verifikasi.")
        except ValueError as e:
            st.error(str(e))

with bulk:
    cols = ["Kategori", "Waktu Publish", "Judul Pemberitaan", "Link Pemberitaan",
            "Username", "Jenis Akun"]
    sample = pd.DataFrame([[q.CATEGORIES[1], "19/06/2026", "PLN Clean Energy Day",
                            "https://www.instagram.com/p/CONTOH123/", "plns2jb", "Medsos Unit"]],
                          columns=cols)
    st.download_button("Unduh template CSV", sample.to_csv(index=False), "template.csv")
    f = st.file_uploader("File CSV. Format tanggal DD/MM/YYYY.", type="csv")
    if f:
        df = pd.read_csv(f, dtype=str, sep=None, engine="python", encoding="utf-8-sig").fillna("")
        df.columns = df.columns.str.strip()
        df = df.rename(columns={"Waktu Publish (Tgl/Bln/Thn)": "Waktu Publish",
                                "Link Pemberitaan / Scan File": "Link Pemberitaan",
                                "Username / Nama Akun / Nama Channel": "Username"})
        missing = [c for c in cols if c not in df.columns]
        if missing:
            st.error("Kolom tidak ditemukan: " + ", ".join(missing))
        else:
            seen, notes = set(), []
            for r in df.to_dict("records"):
                link = r["Link Pemberitaan"].strip()
                p = detect_platform(link)
                if not p:
                    notes.append("domain tidak valid")
                elif q.url_exists(link) or normalize_url(link) in seen:
                    notes.append("duplikat")
                elif pd.isna(pd.to_datetime(r["Waktu Publish"], dayfirst=True, errors="coerce")):
                    notes.append("tanggal tidak valid")
                else:
                    seen.add(normalize_url(link))
                    notes.append("siap")
            df.insert(0, "Hasil cek", notes)
            st.dataframe(df, hide_index=True)
            ready = df[df["Hasil cek"] == "siap"]
            if st.button(f"Simpan {len(ready)} baris", type="primary", disabled=ready.empty):
                saved, errors = 0, []
                for i, r in ready.iterrows():
                    try:
                        q.add_post(unit_id, r["Kategori"].strip(),
                                   pd.to_datetime(r["Waktu Publish"], dayfirst=True).date(),
                                   r["Judul Pemberitaan"], r["Link Pemberitaan"],
                                   r["Username"], r["Jenis Akun"].strip())
                        saved += 1
                    except ValueError as e:
                        errors.append(f"Baris {i + 2}: {e}")
                st.success(f"{saved} baris tersimpan.")
                for e in errors:
                    st.error(e)

with mine:
    d = q.get_posts(unit_id=unit_id)
    st.dataframe(d[["publish_date", "platform", "category", "title", "url", "score",
                    "review_status", "review_note"]], hide_index=True,
                 column_config={"url": st.column_config.LinkColumn()})
