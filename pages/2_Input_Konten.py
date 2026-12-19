# File: pages/2_Input_Konten.py
"""Halaman input konten media sosial."""
from datetime import date

import streamlit as st

from core import auth
from core.scoring import TIER_SCORE, hitung_skor
from core.utils import JENIS_AKUN, KATEGORI_ISU, PLATFORMS, validasi_konten
from db import queries as q

if st.session_state.get("user") is None:
 auth.halaman_login()
 st.stop()

auth.sidebar_user()
user = st.session_state["user"]

st.title("📝 Input Konten")
units = q.list_units()
tier_list = list(TIER_SCORE.keys())

with st.form("form_konten", clear_on_submit=True):
 c1, c2 = st.columns(2)
 unit = c1.selectbox("Unit", units)
 tanggal = c2.date_input("Tanggal", date.today())

 kategori = st.selectbox("Kategori Isu", KATEGORI_ISU)
 judul = st.text_input("Judul Pemberitaan")
 link = st.text_input("Link Pemberitaan")

 c3, c4, c5 = st.columns(3)
 akun = c3.text_input("Akun / Nama Channel")
 jenis_akun = c4.selectbox("Jenis Akun", JENIS_AKUN)
 platform = c5.selectbox("Platform Media", PLATFORMS)

 kategori_media = st.selectbox("Kategori Media (Tier)", tier_list)

 preview = hitung_skor(kategori_media, platform, jenis_akun)
 st.caption(f"Perkiraan skor: **{preview}**")

 submitted = st.form_submit_button("Simpan Konten", use_container_width=True)

 if submitted:
 data = {
 "unit": unit,
 "tanggal": tanggal.isoformat(),
 "kategori_isu": kategori,
 "judul": judul,
 "link": link,
 "akun": akun,
 "jenis_akun": jenis_akun,
 "platform": platform,
 "kategori_media": kategori_media,
 "skor": preview,
 "created_by": user.get("username", ""),
 }
 errors = validasi_konten(data)
 if errors:
 for e in errors:
 st.error(e)
 else:
 q.insert_content(data)
 st.success(f"✅ Konten disimpan · skor {preview}")

st.divider()
st.subheader("10 Konten Terakhir")
rows = q.list_contents()[:10]
if rows:
 st.dataframe(rows, use_container_width=True, hide_index=True)
else:
 st.caption("Belum ada data.")
