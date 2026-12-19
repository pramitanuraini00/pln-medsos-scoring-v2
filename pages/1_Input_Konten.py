import streamlit as st
from datetime import date
from db import queries as q
from core import auth
from core.scoring import load_settings,hitung_skor
from core.utils import PLATFORMS,JENIS_AKUN,KATEGORI_ISU,TIER_SCORES,validasi_konten
if not st.session_state.get("user"): auth.halaman_login(); st.stop()
auth.sidebar_user()
st.title("📝 Input Konten")
units=q.list_units()
if not units:
    st.warning("Belum ada unit aktif. Hubungi admin."); st.stop()
unit_options={u["nama"]:u["id"] for u in units}
settings=load_settings()
with st.form("form_konten",clear_on_submit=True):
    c1,c2=st.columns(2)
    unit_name=c1.selectbox("Unit",list(unit_options))
    tanggal=c2.date_input("Tanggal publikasi",date.today())
    kategori=st.selectbox("Kategori isu",KATEGORI_ISU)
    judul=st.text_input("Judul konten")
    link=st.text_input("URL konten media sosial")
    c3,c4,c5=st.columns(3)
    akun=c3.text_input("Nama akun/channel")
    jenis=c4.selectbox("Jenis akun",JENIS_AKUN)
    platform=c5.selectbox("Platform",PLATFORMS)
    tier=st.selectbox("Kategori media / tier",list(TIER_SCORES))
    score=hitung_skor(tier,platform,jenis,settings)
    st.info(f"Estimasi skor: {score:,.2f}")
    submit=st.form_submit_button("Simpan konten",type="primary",use_container_width=True)
if submit:
    data={"unit_id":unit_options[unit_name],"tanggal":tanggal.isoformat(),"kategori_isu":kategori,
          "judul":judul.strip(),"link":link.strip(),"akun":akun.strip(),"jenis_akun":jenis,
          "platform":platform,"kategori_media":tier,"skor":score,"created_by":st.session_state.user["username"]}
    errors=validasi_konten(data)
    if errors:
        for err in errors: st.error(err)
    elif q.link_exists(data["link"]):
        st.error("URL ini sudah pernah dimasukkan.")
    else:
        try:
            q.add_content(data); st.success("Konten berhasil disimpan dan menunggu verifikasi.")
        except Exception as e: st.error(f"Gagal menyimpan konten: {e}")
st.divider()
st.subheader("Konten terbaru")
rows=q.list_contents()
if rows: st.dataframe(rows[:20],use_container_width=True,hide_index=True)
