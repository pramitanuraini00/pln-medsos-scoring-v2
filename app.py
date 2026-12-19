import streamlit as st
import pandas as pd
from db.init_db import init_db
from db import queries as q
from core import auth
from core.scoring import load_settings, ringkas
from core.utils import format_angka

st.set_page_config(page_title="PLN Medsos Scoring",page_icon="⚡",layout="wide")
init_db()
if not st.session_state.get("user"):
    auth.halaman_login()
    st.stop()
auth.sidebar_user()
st.title("⚡ PLN Medsos Scoring")
st.caption("Dashboard pemantauan kinerja konten media sosial per unit.")
settings=load_settings()
all_rows=q.list_contents()
valid_rows=[r for r in all_rows if r["status"]=="valid"]
summary=ringkas(all_rows,settings)
a,b,c,d=st.columns(4)
a.metric("Total Skor Valid",format_angka(summary["total_skor"]))
b.metric("Target Total",format_angka(summary["target_total"]))
c.metric("Konten Valid",summary["total_konten"])
d.metric("Capaian",f'{summary["persen"]:.1f}%')
st.progress(min(summary["persen"]/100,1.0))
st.divider()
st.subheader("Capaian per Unit")
unit_scores=q.score_by_unit()
if unit_scores:
    df=pd.DataFrame(unit_scores)
    df["Capaian (%)"]=df["total_skor"].apply(lambda x: round(x/settings["target_per_unit"]*100,1) if settings["target_per_unit"] else 0)
    st.dataframe(df.rename(columns={"nama":"Unit","jumlah_konten":"Jumlah Konten","total_skor":"Total Skor"}),use_container_width=True,hide_index=True)
    st.bar_chart(df.set_index("nama")["total_skor"])
else:
    st.info("Belum ada unit atau konten.")
st.subheader("Ringkasan Platform")
if valid_rows:
    platform=pd.DataFrame(list(summary["per_platform"].items()),columns=["Platform","Skor"]).set_index("Platform")
    st.bar_chart(platform)
st.subheader("10 Konten Terbaru")
if all_rows:
    st.dataframe(pd.DataFrame(all_rows[:10])[["tanggal","unit","judul","platform","status","skor"]],use_container_width=True,hide_index=True)
else:
    st.info("Belum ada konten. Buka menu Input Konten.")
