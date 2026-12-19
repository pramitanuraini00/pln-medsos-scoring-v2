
"""Entry point PLN Medsos Scoring."""

import streamlit as st

from db.init_db import init_db
from core import auth
from core.scoring import load_settings, ringkas
from core.utils import format_angka
from db import queries as q


# KONFIGURASI HALAMAN
st.set_page_config(
    page_title="PLN Medsos Scoring",
    page_icon="⚡",
    layout="wide"
)

# INISIALISASI DATABASE
init_db()

# AUTENTIKASI
auth.require_login()

# AMBIL DATA
settings = load_settings()
rows = q.list_contents() or []
summary = ringkas(rows, settings) or {}


# TAMPILAN
st.markdown("""
<style>
.stApp {
    background: #f5f8fc;
}
[data-testid="stMetric"] {
    background: white;
    padding: 16px;
    border: 1px solid #e2eaf3;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.title("⚡ PLN Medsos Scoring")
st.caption(
    "Dashboard pemantauan kinerja publikasi media sosial per unit."
)


# METRIK
a, b, c, d = st.columns(4)

a.metric(
    "Total Konten",
    format_angka(summary.get("total_konten", 0))
)

b.metric(
    "Total Skor",
    format_angka(summary.get("total_skor", 0))
)

c.metric(
    "Target Total",
    format_angka(summary.get("target_total", 0))
)

d.metric(
    "Capaian",
    f"{summary.get('persen', 0):.1f}%"
)

st.divider()


# CAPAIAN UNIT
st.subheader("Capaian per Unit")

units = q.list_units() or []
per_unit = summary.get("per_unit", {})

if units:
    cols = st.columns(3)

    for i, unit in enumerate(units):
        score = per_unit.get(unit["nama"], 0)
        target = float(settings.get("target_per_unit", 0) or 0)

        pct = score / target * 100 if target else 0

        with cols[i % 3]:
            with st.container(border=True):
                st.markdown(f"**{unit['nama']}**")
                st.write(
                    f"Skor {format_angka(score)} "
                    f"dari {format_angka(target)}"
                )
                st.progress(min(max(pct / 100, 0), 1))
                st.caption(f"Capaian {pct:.1f}%")
else:
    st.info("Belum ada unit.")


# GRAFIK
left, right = st.columns(2)

with left:
    st.subheader("Skor per Platform")

    platform = summary.get("per_platform", {})

    if platform:
        st.bar_chart(platform)
    else:
        st.info("Belum ada data platform.")

with right:
    st.subheader("Skor per Kategori")

    kategori = summary.get("per_kategori", {})

    if kategori:
        st.bar_chart(kategori)
    else:
        st.info("Belum ada data kategori.")


# KONTEN TERBARU
st.subheader("10 Konten Terbaru")

if rows:
    data = [
        {
            "Tanggal": r["tanggal"],
            "Unit": r["unit"],
            "Judul": r["judul"],
            "Platform": r["platform"],
            "Status": r["review_status"],
            "Skor": r["skor"]
        }
        for r in rows[:10]
    ]

    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info(
        "Belum ada konten. Tambahkan melalui menu Input Konten."
    )
