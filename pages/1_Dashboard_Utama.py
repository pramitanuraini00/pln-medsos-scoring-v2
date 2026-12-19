
import streamlit as st
import pandas as pd

from db.init_db import init_db

# Buat tabel database sebelum query login
init_db()

from core.auth import require_login
from core.scoring import load_settings, ringkas
from core.utils import format_angka
from db import queries as q
# =====================================
# AUTENTIKASI
# =====================================
require_login()

st.title("📊 Dashboard Utama")
st.caption("Ringkasan skor konten media sosial dan capaian setiap unit.")


# =====================================
# AMBIL DATA
# =====================================
settings = load_settings()
rows = q.list_contents() or []

summary = ringkas(rows, settings) or {}

# Gunakan get agar tidak terjadi KeyError
total_konten = summary.get("total_konten", len(rows))
total_skor = summary.get("total_skor", 0)
target_total = summary.get(
    "target_total",
    settings.get("target_total", 0)
)
persen = summary.get("persen", 0)

per_unit = summary.get("per_unit", {})
per_platform = summary.get("per_platform", {})
per_kategori = summary.get(
    "per_kategori",
    summary.get("per_kategori_isu", {})
)


# =====================================
# KARTU RINGKASAN
# =====================================
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Konten",
    format_angka(total_konten)
)

col2.metric(
    "Total Skor",
    format_angka(total_skor)
)

col3.metric(
    "Target Total",
    format_angka(target_total)
)

col4.metric(
    "Capaian",
    f"{persen:.1f}%"
)

st.divider()


# =====================================
# SKOR PER UNIT
# =====================================
st.subheader("Skor per Unit")

if per_unit:
    unit_df = pd.DataFrame(
        list(per_unit.items()),
        columns=["Unit", "Skor"]
    )

    unit_df = unit_df.sort_values(
        "Skor",
        ascending=False
    )

    target_per_unit = float(
        settings.get("target_per_unit") or 0
    )

    if target_per_unit > 0:
        unit_df["Capaian (%)"] = unit_df["Skor"].apply(
            lambda x: round(
                float(x) / target_per_unit * 100, 1
            )
        )
    else:
        unit_df["Capaian (%)"] = 0.0

    st.dataframe(
        unit_df,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("Belum ada data unit.")


st.divider()


# =====================================
# GRAFIK
# =====================================
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Skor per Platform")

    if per_platform:
        platform_df = pd.DataFrame(
            list(per_platform.items()),
            columns=["Platform", "Skor"]
        ).set_index("Platform")

        st.bar_chart(platform_df)

    else:
        st.info("Belum ada data platform.")


with right_col:
    st.subheader("Skor per Kategori Isu")

    if per_kategori:
        category_df = pd.DataFrame(
            list(per_kategori.items()),
            columns=["Kategori", "Skor"]
        ).set_index("Kategori")

        st.bar_chart(category_df)

    else:
        st.info("Belum ada data kategori.")


st.divider()


# =====================================
# KONTEN TERBARU
# =====================================
st.subheader("10 Konten Terbaru")

if rows:
    latest = pd.DataFrame(rows).head(10)

    columns = [
        "tanggal",
        "unit",
        "judul",
        "platform",
        "kategori",
        "skor",
        "review_status"
    ]

    visible = [
        column
        for column in columns
        if column in latest.columns
    ]

    if visible:
        st.dataframe(
            latest[visible],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Data konten belum memiliki kolom yang sesuai.")

else:
    st.info(
        "Belum ada konten. Silakan tambahkan melalui menu Input Konten."
    )
