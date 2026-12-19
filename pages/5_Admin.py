"""Halaman admin: pengaturan target."""
import streamlit as st

from core import auth
from db import queries as q

if st.session_state.get("user") is None:
 auth.halaman_login()
 st.stop()

auth.sidebar_user()
auth.require_admin()

st.title("⚙️ Admin — Pengaturan")

tpu = q.get_setting("target_per_unit", 6000)
tt = q.get_setting("target_total", 54000)

with st.form("form_target"):
 c1, c2 = st.columns(2)
 new_tpu = c1.number_input("Target per Unit", value=int(tpu), step=500)
 new_tt = c2.number_input("Target Total", value=int(tt), step=500)
 if st.form_submit_button("Simpan Pengaturan"):
 q.set_setting("target_per_unit", new_tpu)
 q.set_setting("target_total", new_tt)
 st.success("Pengaturan disimpan.")
 st.rerun()

st.divider()
st.subheader("Statistik Sistem")
st.write(f"Total konten tersimpan: **{len(q.list_contents())}**")
st.write(f"Total unit: **{len(q.list_units())}**")
