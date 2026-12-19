import streamlit as st
from db import queries as q
from core import auth
from core.utils import PLATFORM_FACTOR,JENIS_FACTOR,TIER_SCORES
if not st.session_state.get("user"): auth.halaman_login(); st.stop()
auth.sidebar_user(); auth.require_admin()
st.title("⚙️ Master Aturan Scoring")
st.caption("Perubahan aturan hanya berlaku untuk perhitungan konten baru. Konten lama tidak dihitung ulang otomatis.")
pf=q.get_setting("platform_factor",PLATFORM_FACTOR)
jf=q.get_setting("jenis_factor",JENIS_FACTOR)
ts=q.get_setting("tier_score",TIER_SCORES)
with st.form("rules"):
    st.subheader("Bobot platform")
    pf_new={k:st.number_input(k,min_value=0.0,max_value=10.0,value=float(v),step=0.05,key="pf"+k) for k,v in pf.items()}
    st.subheader("Bobot jenis akun")
    jf_new={k:st.number_input(k,min_value=0.0,max_value=10.0,value=float(v),step=0.05,key="jf"+k) for k,v in jf.items()}
    st.subheader("Skor tier")
    ts_new={k:st.number_input(k,min_value=0.0,value=float(v),step=1.0,key="ts"+str(i)) for i,(k,v) in enumerate(ts.items())}
    if st.form_submit_button("Simpan aturan",type="primary"):
        q.set_setting("platform_factor",pf_new); q.set_setting("jenis_factor",jf_new); q.set_setting("tier_score",ts_new)
        st.success("Aturan scoring berhasil disimpan.")
