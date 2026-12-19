# File: core/auth.py
"""Autentikasi dan guard halaman."""
import hashlib

import streamlit as st

from db import queries as q

def hash_password(pw: str) -> str:
 return hashlib.sha256(pw.encode("utf-8")).hexdigest()

def verify(username: str, password: str):
 user = q.get_user(username.strip())
 if user and user["password"] == hash_password(password):
 return user
 return None

def halaman_login():
 """Form login sederhana."""
 st.title("⚡ PLN Medsos Scoring")
 st.caption("PLN UID Sumatera Selatan, Jambi & Bengkulu — silakan masuk")

 with st.form("form_login"):
 username = st.text_input("Username")
 password = st.text_input("Password", type="password")
 submit = st.form_submit_button("Masuk", use_container_width=True)

 if submit:
 user = verify(username, password)
 if user:
 st.session_state["user"] = {
 "id": user["id"],
 "username": user["username"],
 "role": user["role"],
 "nama": user["nama"],
 }
 st.rerun()
 else:
 ```python
# File: core/auth.py (lanjutan dari baris terakhir)
 st.error("Username atau password salah.")
 return None

def sidebar_user():
 """Tampilkan info user + tombol logout di sidebar."""
 user = st.session_state.get("user", {})
 st.sidebar.markdown(f"**{user.get('nama', '')}**")
 st.sidebar.caption(f"@{user.get('username', '')} · {user.get('role', '')}")
 if st.sidebar.button("Logout", use_container_width=True):
 st.session_state.pop("user", None)
 st.rerun()

def require_admin():
 """Guard: hentikan halaman jika user bukan admin."""
 user = st.session_state.get("user", {})
 if user.get("role") != "admin":
 st.error("Halaman ini hanya untuk Admin.")
 st.stop()
