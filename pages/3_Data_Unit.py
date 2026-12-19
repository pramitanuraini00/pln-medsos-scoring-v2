# File: pages/3_Data_Unit.py
"""Master data unit."""
import streamlit as st

from core import auth
from db import queries as q

if st.session_state.get("user") is None:
 auth.halaman_login()
 st.stop()

auth.sidebar_user()

st.title("🏢 Data Unit")

units = q.list_units()
st.caption(f"Total {len(units)} unit terdaftar.")

with st.form("form_unit", clear_on_submit=True):
 nama = st.text_input("Nama Unit Baru")
 if st.form_submit_button("Tambah Unit"):
 if nama.strip():
 q.add_unit(nama.strip().upper())
 st.success(f"Unit {nama.upper()} ditambahkan.")
 st.rerun()
 else:
 st.warning("Nama unit kosong.")

st.divider()
for u in units:
 c1, c2 = st.columns([4, 1])
 c1.write(u)
 if c2.button("Hapus", key=f"del_{u}"):
 q.delete_unit(u)
 st.rerun()
