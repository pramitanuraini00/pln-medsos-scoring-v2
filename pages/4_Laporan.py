"""Halaman laporan + ekspor."""
from datetime import date

import pandas as pd
import streamlit as st

from core import auth
from core.scoring import dataframe_ringkas
from db import queries as q

if st.session_state.get("user") is None:
 auth.halaman_login()
 st.stop()

auth.sidebar_user()

st.title("📄 Laporan")

units = ["Semua"] + q.list_units()
c1, c2, c3 = st.columns(3)
unit_sel = c1.selectbox("Unit", units)
start = c2.date_input("Dari Tanggal", date(2026, 1, 1))
end = c3.date_input("Sampai Tanggal", date.today())

unit_filter = None if unit_sel == "Semua" else unit_sel
rows = q.list_contents(
 unit=unit_filter, start=start.isoformat(), end=end.isoformat()
)

df = dataframe_ringkas(rows)
st.caption(f"{len(df)} baris · total skor {df['skor'].sum() if not df.empty else 0:.0f}")

st.dataframe(df, use_container_width=True, hide_index=True)

if not df.empty:
 csv = df.to_csv(index=False).encode("utf-8")
 st.download_button(
 "⬇️ Unduh CSV",
 data=csv,
 file_name=f"laporan_{unit_sel.lower()}_{date.today().isoformat()}.csv",
 mime="text/csv",
 )
