import runpy
from pathlib import Path

import pandas as pd
import streamlit as st

from db import queries as q
from utils import ui

st.set_page_config(page_title="Skoring Medsos PLN UID S2JB", page_icon="⚡", layout="wide")
ROOT = Path(__file__).resolve().parent
MONTHS = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
          "September", "Oktober", "November", "Desember"]


@st.cache_resource
def _init():
    q.init_schema()


_init()
ui.inject()


def login():
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        st.html('<div class="hero"><small>PLN UID S2JB</small><h1>⚡ Skoring Media Sosial</h1>'
                '<p>Masuk untuk memantau dan melaporkan konten unit.</p></div>')
        with st.form("login"):
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            if st.form_submit_button("Masuk", type="primary", width="stretch"):
                user = q.authenticate(u.strip(), p)
                if user:
                    st.session_state.user = user
                    st.rerun()
                st.error("Username atau password salah.")


user = st.session_state.get("user")
if not user:
    login()
    st.stop()

admin = user["role"] == "admin_induk"
all_posts = q.get_posts()
months = sorted({(d.year, d.month) for d in all_posts.publish_date}, reverse=True)


def month_label(m):
    return "Semua periode" if m is None else f"{MONTHS[m[1] - 1]} {m[0]}"


def set_units(value):
    for u in q.UNITS:
        st.session_state[f"unit-{u}"] = value


with st.sidebar:
    st.html('<div class="brand"><i>⚡</i><div><span>PLN UID S2JB</span><b>Skoring Medsos</b></div></div>')
    with st.container(border=True, key="card-role"):
        st.caption("PERAN PENGGUNA")
        st.write(user["username"])
        st.caption("Akses penuh: input, kurasi, ekspor, dan master aturan." if admin
                   else f"Admin unit: {user['unit_name']}")
    period = st.selectbox("Periode laporan", [None, *months], format_func=month_label)
    with st.container(border=True, key="card-units"):
        st.caption("FILTER UNIT")
        a, b = st.columns(2)
        a.button("Semua", on_click=set_units, args=(True,), width="stretch")
        b.button("Reset", on_click=set_units, args=(False,), width="stretch")
        with st.container(height=230, border=False):
            selected = []
            for u in q.UNITS:
                st.session_state.setdefault(f"unit-{u}", True)
                if st.checkbox(u, key=f"unit-{u}"):
                    selected.append(u)
    with st.container(border=True, key="card-rules"):
        st.caption("ATURAN BOBOT SKOR (TEMP)")
        rules = q.get_table(q.scoring_rules).groupby("platform").points.agg(["min", "max"])
        html = ""
        for p in q.PLATFORMS:
            if p in rules.index:
                lo, hi = rules.loc[p, "min"], rules.loc[p, "max"]
                html += f'<div class="rule"><span>{p}</span><b>{lo if lo == hi else f"{lo} - {hi}"} poin</b></div>'
        st.html(html)
    if st.button("Keluar", width="stretch"):
        st.session_state.clear()
        st.rerun()

df = all_posts[all_posts.unit.isin(selected)]
if period:
    df = df[df.publish_date.map(lambda d: (d.year, d.month) == period)]

ui_label = month_label(period)
st.html(f'<div class="hero"><small>Kertas Kerja Skoring Medsos PLN UID S2JB · {ui_label}</small>'
        '<h1>Dashboard Monitoring &amp; Skoring Media Sosial</h1>'
        '<p>Pemantauan capaian konten lintas UP3, UP2D S2JB, dan Kantor Induk secara terpusat.</p></div>')

valid = df[df.review_status == "valid"]
rank = valid.groupby("unit").score.sum().reindex(selected, fill_value=0).sort_values(ascending=False)
has_top = len(rank) and rank.iloc[0] > 0
k = st.columns(4)
ui.kpi(k[0], "TOTAL SKOR VALID", ui.fmt(valid.score.sum()), "Akumulasi poin konten terverifikasi", ui.BLUE)
ui.kpi(k[1], "KONTEN TERVERIFIKASI", ui.fmt(len(valid)), "Disetujui admin induk", ui.CYAN)
ui.kpi(k[2], "MENUNGGU VERIFIKASI", ui.fmt((df.review_status == "pending").sum()), "Dalam antrean kurasi", ui.YELLOW)
ui.kpi(k[3], "UNIT SKOR TERTINGGI", rank.index[0] if has_top else "-",
       f"{ui.fmt(rank.iloc[0])} poin valid" if has_top else "Belum ada skor", ui.RED)

views = {"Ringkasan & Peringkat": "1_Dashboard_Utama.py", "Input Konten Unit": "2_Input_Konten.py"}
if admin:
    views["Antrean Verifikasi"] = "3_Verifikasi_Audit.py"
    views["Master & Impor"] = "4_Master_Aturan.py"
view = st.segmented_control("Menu", list(views), default=next(iter(views)), required=True,
                            label_visibility="collapsed", width="stretch", key="view")
st.session_state.filtered = df
st.session_state.selected_units = selected
st.session_state.period_label = ui_label
runpy.run_path(str(ROOT / "pages" / views[view]))
