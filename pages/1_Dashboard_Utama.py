# File: pages/1_Dashboard_Utama.py
"""Halaman dashboard utama."""
import pandas as pd
import streamlit as st

from core import auth
from core.scoring import load_settings, ringkas
from core.utils import format_angka
from db import queries as q

if st.session_state.get("user") is None:
 auth.halaman_login()
 st.stop()

auth.sidebar_user()
settings = load_settings()
rows = q.list_contents()
r = ringkas(rows, settings)

st.title("📊 Dashboard Utama")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Konten", r["total_konten"])
c2.metric("Total Skor", format_angka(r["total_skor"]))
c3.metric("Target Total", format_angka(r["target_total"]))
c4.metric("Capaian", f"{r['persen']:.1f}%")

st.divider()
st.subheader("Skor per Unit")
if r["per_unit"]:
 df = pd.DataFrame(
 sorted(r["per_unit"].items(), key=lambda x: -x[1]),
 columns=["Unit", "Skor"],
 )
 df["Capaian %"] = df["Skor"].apply(
 lambda v: f"{v / settings['target_per_unit'] * 100:.1f}%"
 )
 st.dataframe(df, use_container_width=True, hide_index=True)
else:
 st.info("Belum ada data konten.")

st.divider()
col1, col2 = st.columns(2)
with col1:
 st.subheader("Skor per Platform")
 if r["per_platform"]:
 st.bar_chart(pd.DataFrame(r["per_platform"].items(), columns=["Platform", "Skor"]).set_index("Platform"))
 else:
 st.caption("—")
with col2:
 st.subheader("Skor per Kategori Isu")
 if r["per_kategori"]:
 st.bar_chart(pd.DataFrame(r["per_kategori"].items(), columns=["Kategori", "Skor"]).set_index("Kategori"))
 else:
 st.caption("—")
