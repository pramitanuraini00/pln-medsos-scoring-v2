# File: app.py
"""Entry point aplikasi PLN Medsos Scoring."""
import streamlit as st

from core import auth
from core.scoring import load_settings, ringkas
from db import queries as q
from db.init_db import init_db

st.set_page_config(page_title="PLN Medsos Scoring", page_icon="⚡", layout="wide")

init_db()

if st.session_state.get("user") is None:
  auth.halaman_login()
  st.stop()

auth.sidebar_user()
user = st.session_state["user"]
settings = load_settings()

st.title("⚡ Dashboard PLN Medsos Scoring")
st.caption("Ringkasan capaian konten media sosial per unit. Gunakan menu di sidebar untuk navigasi.")

rows = q.list_contents()
r = ringkas(rows, settings)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Skor", f"{r['total_skor']:,.0f}".replace(",", "."))
c2.metric("Target", f"{settings['target_total']:,.0f}".replace(",", "."))
c3.metric("Capaian", f"{r['total_skor'] / settings['target_total'] * 100:.1f}%".replace(".", ","))
c4.metric("Jumlah Konten", f"{r['jumlah_konten']:,}".replace(",", "."))

st.progress(min(r["total_skor"] / settings["target_total"], 1.0))

st.divider()
st.subheader("Selamat datang, " + user["nama"])
st.markdown(
  """
  **Menu:**
  - `1 Dashboard` — grafik capaian per unit & platform
  - `2 Input Konten` — tambah konten satuan atau impor CSV massal
  - `3 Data Unit` — kelola daftar unit kerja
  - `4 Laporan` — rekap & unduh Excel/CSV
  - `5 Admin` — pengguna, target, dan pengaturan bobot
  """
)

# File: app.py  — halaman 2: Skor
import pandas as pd, streamlit as st
from db.queries import get_settings, query_contents
from scoring import hitung_skor

st.title("Skor & Peringkat")
s = get_settings()
rows = query_contents()
if not rows:
  st.info("Belum ada data untuk diskor.")
  st.stop()

df = pd.DataFrame([hitung_skor(r, s) for r in rows])

total = df["skor"].sum()
target = float(s.get("target_total", 54000))
c1, c2, c3 = st.columns(3)
c1.metric("Total Skor", f"{total:,.0f}".replace(",", "."))
c2.metric("Target", f"{target:,.0f}".replace(",", "."))
c3.metric("Capaian", f"{(total/target*100 if target else 0):.1f}%")

per_unit = (
  df.groupby("unit")["skor"].sum().reset_index()
  .assign(capaian=lambda x: x["skor"] / float(s.get("target_per_unit", 6000)) * 100)
  .sort_values("skor", ascending=False)
)
st.markdown("### Skor per Unit")
st.dataframe(per_unit, use_container_width=True, hide_index=True)
st.bar_chart(per_unit.set_index("unit")["skor"])

st.markdown("### Top 20 Konten")
top = df.nlargest(20, "skor")[
  "tanggal", "unit", "platform", "jenis", "judul", "skor"
]
st.dataframe(top, use_container_width=True, hide_index=True)

# File: app.py  — halaman 3: Pengaturan
import streamlit as st
from db.queries import get_settings, save_settings, list_users, add_user, delete_user, list_log, catat_log

st.title("Pengaturan Bobot")
s = get_settings()
with st.form("set_bobot"):
  kolom = ["tiktok", "youtube", "instagram", "facebook", "x",
  "influencer", "kampanye", "organik",
  "views", "likes", "comments", "shares"]
  vals = {}
  for i in range(0, len(kolom), 3):
  cols = st.columns(3)
  for j, k in enumerate(kolom[i:i+3]):
  vals[f"bobot_{k}"] = cols[j].number_input(
  k.capitalize(), value=float(s.get(f"bobot_{k}", 1.0)), step=0.1
  )
  cols2 = st.columns(2)
  vals["target_per_unit"] = cols2[0].number_input(
  "Target / Unit", value=float(s.get("target_per_unit", 6000)), step=100
  )
  vals["target_total"] = cols2[1].number_input(
  "Target Total", value=float(s.get("target_total", 54000)), step=100
  )
  if st.form_submit_button("Simpan"):
  save_settings(vals)
  catat_log(st.session_state["user"], "update settings")
  st.success("Tersimpan.")
  st.rerun()

st.markdown("### Manajemen User")
st.dataframe(pd.DataFrame(list_users()), use_container_width=True, hide_index=True)
with st.form("form_user", clear_on_submit=True):
  u = st.text_input("Username baru")
  p = st.text_input("Password", type="password")
  r = st.selectbox("Role", ["operator", "admin"])
  if st.form_submit_button("Tambah"):
  if u and p:
  add_user(u, _hash(p), r)
  st.rerun()

st.markdown("### Log Aktivitas (100 terakhir)")
st.dataframe(pd.DataFrame(list_log(100)), use_container_width=True, hide_index=True)
