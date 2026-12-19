import streamlit as st
from db import queries as q
from core import auth
if not st.session_state.get("user"): auth.halaman_login(); st.stop()
auth.sidebar_user()
st.title("🏢 Data Unit")
if st.session_state.user["role"]=="admin":
    with st.form("add_unit",clear_on_submit=True):
        name=st.text_input("Nama unit baru")
        if st.form_submit_button("Tambah unit",type="primary"):
            if name.strip():
                try: q.add_unit(name.strip()); st.success("Unit ditambahkan."); st.rerun()
                except Exception as e: st.error(f"Unit gagal ditambahkan: {e}")
            else: st.warning("Nama unit wajib diisi.")
units=q.list_units(only_active=False)
if units:
    for u in units:
        a,b,c=st.columns([5,2,2])
        a.write(u["nama"])
        b.write("Aktif" if u["aktif"] else "Nonaktif")
        if st.session_state.user["role"]=="admin":
            if u["aktif"] and b.button("Nonaktifkan",key=f"off{u['id']}"):
                q.toggle_unit(u["id"],0); st.rerun()
            if not u["aktif"] and b.button("Aktifkan",key=f"on{u['id']}"):
                q.toggle_unit(u["id"],1); st.rerun()
            if c.button("Hapus",key=f"del{u['id']}"):
                try: q.delete_unit(u["id"]); st.rerun()
                except ValueError as e: st.error(str(e))
else: st.info("Belum ada data unit.")
