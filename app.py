# File: app.py
"""Entry point aplikasi PLN Medsos Scoring."""
import streamlit as st

from core import auth
from core.scoring import load_settings, ringkas
from db import queries as q
from db.init_db import init_db

def fmt_num(x):
 """Format angka dengan pemisah ribuan gaya Indonesia."""
 return f"{int(round(float(x))):,}".replace(",", ".")

st.set_page_config(
 page_title="PLN Medsos Scoring",
 page_icon="⚡",
 layout="wide",
)

init_db()

if st.session_state.get("user") is None:
 auth.halaman_login()
 st.stop()

auth.sidebar_user()
settings = load_settings()

st.title("Dashboard PLN Medsos Scoring")
st.caption(
 "Ringkasan capaian konten media sosial per unit. "
 "Gunakan menu di sidebar untuk navigasi."
)

rows = q.list_contents()
r = ringkas(rows, settings)

target_total = settings.get("target_total", 0) or 0
pct_all = (r["total_skor"] / target_total * 100) if target_total else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Skor", fmt_num(r["total_skor"]))
c2.metric("Target Total", fmt_num(target_total))
c3.metric("Total Konten", fmt_num(r["total_konten"]))
c4.metric("Capaian", f"{pct_all:.1f}%")

st.divider()

st.subheader("Ringkasan per Unit")
units = q.list_units()

per_unit = {}
for row in rows:
 per_unit.setdefault(row["unit_id"], []).append(row)

if not units:
 st.info("Belum ada unit terdaftar.")
else:
 target_unit = settings.get("target_per_unit", 0) or 0
 cols = st.columns(3)
 for idx, unit in enumerate(units):
 col = cols[idx % 3]
 unit_rows = per_unit.get(unit["id"], [])
 agg = ringkas(unit_rows, settings)
 pct = (agg["total_skor"] / target_unit * 100) if target_unit else 0

 with col:
 with st.container(border=True):
 st.markdown(f"**{unit['nama']}**")
 st.write(
 f"Skor: **{fmt_num(agg['total_skor'])}** / "
 f"{fmt_num(target_unit)}"
 )
 st.progress(min(pct / 100, 1.0))
 st.caption(
 f"Capaian {pct:.1f}% · {fmt_num(agg['total_konten'])} konten"
 )

st.divider()
st.subheader("10 Konten Terbaru")
if rows:
 sorted_rows = sorted(rows, key=lambda x: x.get("tanggal", ""), reverse=True)
 table = [
 {
 "Tanggal": row.get("tanggal", "-"),
 "Judul": row.get("judul", "-"),
 "Platform": row.get("platform", "-"),
 "Jenis Akun": row.get("jenis_akun", "-"),
 "Skor": row.get("skor", 0),
 }
 for row in sorted_rows[:10]
 ]
 st.dataframe(table, use_container_width=True, hide_index=True)
else:
 st.info("Belum ada konten. Mulai dari menu Input Konten di sidebar.")
