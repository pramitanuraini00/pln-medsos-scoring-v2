"""Dashboard utama PLN Medsos Scoring."""
import pandas as pd
import streamlit as st

from core.auth import require_login
from core.scoring import load_settings, ringkas
from core.utils import format_angka
from db import queries as q

require_login()

st.title("📊 Dashboard Utama")
st.caption("Ringkasan skor konten media sosial dan capaian setiap unit.")

settings = load_settings()
rows = q.list_contents()
summary = ringkas(rows, settings)

# Kartu ringkasan
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Konten", format_angka(summary["total_konten"]))
col2.metric("Total Skor", format_angka(summary["total_skor"]))
col3.metric("Target Total", format_angka(summary["target_total"]))
col4.metric("Capaian", f'{summary["persen"]:.1f}%')

st.divider()

# Skor per unit
st.subheader("Skor per Unit")
if summary["per_unit"]:
    unit_df = pd.DataFrame(
        list(summary["per_unit"].items()),
        columns=["Unit", "Skor"],
    ).sort_values("Skor", ascending=False)

    target_per_unit = float(settings.get("target_per_unit") or 0)
    if target_per_unit > 0:
        unit_df["Capaian (%)"] = unit_df["Skor"].apply(
            lambda score: round(score / target_per_unit * 100, 1)
        )
    else:
        unit_df["Capaian (%)"] = 0.0

    st.dataframe(unit_df, use_container_width=True, hide_index=True)
else:
    st.info("Belum ada data konten untuk ditampilkan.")

st.divider()

# Grafik ringkasan
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Skor per Platform")
    if summary["per_platform"]:
        platform_df = pd.DataFrame(
            list(summary["per_platform"].items()),
            columns=["Platform", "Skor"],
        ).set_index("Platform")
        st.bar_chart(platform_df)
    else:
        st.caption("Belum ada data platform.")

with right_col:
    st.subheader("Skor per Kategori Isu")
    if summary["per_kategori"]:
        category_df = pd.DataFrame(
            list(summary["per_kategori"].items()),
            columns=["Kategori", "Skor"],
        ).set_index("Kategori")
        st.bar_chart(category_df)
    else:
        st.caption("Belum ada data kategori.")

st.divider()

# Konten terbaru
st.subheader("10 Konten Terbaru")
if rows:
    latest = pd.DataFrame(rows).head(10)
    visible = [
        column for column in
        ["tanggal", "unit", "judul", "platform", "kategori", "skor", "review_status"]
        if column in latest.columns
    ]
    st.dataframe(
        latest[visible],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("Belum ada konten. Silakan tambahkan melalui menu Input Konten.")
