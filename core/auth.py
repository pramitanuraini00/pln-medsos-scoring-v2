import hashlib
import streamlit as st
from db import queries as q

def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def verify(username,password):
    user=q.get_user(username.strip())
    return user if user and user["password"]==hash_password(password) else None

def halaman_login():
    st.title("⚡ PLN Medsos Scoring")
    st.caption("PLN UID Sumatera Selatan, Jambi, dan Bengkulu")
    with st.form("login"):
        username=st.text_input("Username")
        password=st.text_input("Password",type="password")
        submit=st.form_submit_button("Masuk",type="primary",use_container_width=True)
    if submit:
        user=verify(username,password)
        if user:
            st.session_state["user"]={k:user[k] for k in ("id","username","nama","role")}
            st.rerun()
        st.error("Username atau password salah.")

def sidebar_user():
    user=st.session_state.get("user",{})
    st.sidebar.markdown(f"**{user.get('nama','')}**")
    st.sidebar.caption(f"@{user.get('username','')} · {user.get('role','')}")
    if st.sidebar.button("Keluar",use_container_width=True):
        st.session_state.pop("user",None)
        st.rerun()

def require_admin():
    if st.session_state.get("user",{}).get("role")!="admin":
        st.error("Halaman ini hanya untuk Admin.")
        st.stop()
