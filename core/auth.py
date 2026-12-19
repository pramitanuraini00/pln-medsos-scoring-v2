
import hashlib
import streamlit as st
from db import queries as q


def hash_password(password):
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


def verify(username, password):
    user = q.get_user(username.strip())

    if not user:
        return None

    if user["password"] == hash_password(password):
        return user

    return None


def halaman_login():
    st.title("⚡ PLN Medsos Scoring")
    st.caption(
        "PLN UID Sumatera Selatan, Jambi, dan Bengkulu"
    )

    with st.form("login"):
        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        submit = st.form_submit_button(
            "Masuk",
            type="primary",
            use_container_width=True
        )

    if submit:
        user = verify(username, password)

        if user:
            st.session_state["user"] = {
                "id": user["id"],
                "username": user["username"],
                "nama": user["nama"],
                "role": user["role"]
            }
            st.rerun()
        else:
            st.error("Username atau password salah.")


def sidebar_user():
    user = st.session_state.get("user", {})

    st.sidebar.markdown(
        f"**{user.get('nama', '')}**"
    )

    st.sidebar.caption(
        f"@{user.get('username', '')} · "
        f"{user.get('role', '')}"
    )

    if st.sidebar.button(
        "Keluar",
        use_container_width=True
    ):
        st.session_state.pop("user", None)
        st.rerun()


def require_login():
    if not st.session_state.get("user"):
        halaman_login()
        st.stop()

    sidebar_user()


def require_admin():
    user = st.session_state.get("user", {})

    if user.get("role") != "admin":
        st.error("Halaman ini hanya untuk Admin.")
        st.stop()
