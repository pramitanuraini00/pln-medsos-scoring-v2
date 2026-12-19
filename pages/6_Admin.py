import streamlit as st
from db import queries as q
from db.init_db import hash_password
from core import auth
if not st.session_state.get("user"): auth.halaman_login(); st.stop()
auth.sidebar_user(); auth.require_admin()
st.title("👤 Administrasi")
settings1=q.get_setting("target_per_unit",6000)
settings2=q.get_setting("target_total",54000)
with st.form("targets"):
    a,b=st.columns(2)
    tpu=a.number_input("Target skor per unit",min_value=1,value=int(settings1),step=100)
    tt=b.number_input("Target skor total",min_value=1,value=int(settings2),step=500)
    if st.form_submit_button("Simpan target",type="primary"):
        q.set_setting("target_per_unit",tpu); q.set_setting("target_total",tt); st.success("Target disimpan.")
st.divider()
st.subheader("Pengguna")
users=q.list_users()
if users: st.dataframe(users,use_container_width=True,hide_index=True)
with st.form("new_user",clear_on_submit=True):
    username=st.text_input("Username")
    name=st.text_input("Nama")
    password=st.text_input("Password minimal 8 karakter",type="password")
    role=st.selectbox("Role",["operator","admin"])
    if st.form_submit_button("Simpan pengguna"):
        if not username.strip() or not name.strip() or len(password)<8: st.error("Lengkapi data dan gunakan password minimal 8 karakter.")
        else:
            q.upsert_user(username.strip(),hash_password(password),role,name.strip())
            st.success("Pengguna berhasil disimpan.")
