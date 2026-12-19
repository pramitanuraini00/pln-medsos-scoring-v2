import streamlit as st
from db import queries as q
from core import auth
if not st.session_state.get("user"): auth.halaman_login(); st.stop()
auth.sidebar_user()
auth.require_admin()
st.title("🔎 Verifikasi dan Audit Konten")
status_filter=st.multiselect("Filter status",["pending","valid","ditolak"],default=["pending"])
rows=q.list_contents(status=status_filter or None)
if rows:
    for row in rows:
        with st.container(border=True):
            st.markdown(f"**{row['judul']}** · {row['unit']} · {row['platform']}")
            st.write(row["link"])
            st.caption(f"Tanggal: {row['tanggal']} | Skor: {row['skor']} | Status: {row['status']}")
            with st.form(f"review{row['id']}"):
                decision=st.selectbox("Keputusan",["pending","valid","ditolak"],index=["pending","valid","ditolak"].index(row["status"]),key=f"s{row['id']}")
                note=st.text_input("Catatan verifikasi",value=row.get("catatan",""),key=f"n{row['id']}")
                if st.form_submit_button("Simpan keputusan"):
                    q.update_review(row["id"],decision,note); st.success("Keputusan tersimpan."); st.rerun()
            if st.button("Hapus konten",key=f"del{row['id']}"):
                q.delete_content(row["id"]); st.rerun()
else: st.info("Tidak ada konten pada filter ini.")
