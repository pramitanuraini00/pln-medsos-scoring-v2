from html import escape

import plotly.graph_objects as go
import streamlit as st

from db.queries import CATEGORIES
from utils import ui
from utils.export_excel import build_report

df = st.session_state.filtered
units = st.session_state.selected_units
valid = df[df.review_status == "valid"]

left, right = st.columns([1.35, 1])
with left, st.container(border=True, key="card-rank", height=470):
    ui.title("Peringkat Total Skor per Unit", "Berdasarkan skor konten berstatus valid pada periode terpilih")
    rank = valid.groupby("unit").score.sum().reindex(units, fill_value=0).sort_values(ascending=False, kind="stable")
    top = max(rank.max() if len(rank) else 0, 1)
    badge = ["#FFD500", "#D9E2EC", "#F3C99A"]
    html = ""
    for i, (u, s) in enumerate(rank.items()):
        bg = badge[i] if i < 3 else "transparent"
        html += (f'<div class="rank"><em style="background:{bg}">{i + 1}</em><span>{escape(u)}</span>'
                 f'<div class="track"><div class="fill" style="width:{100 * s / top:.1f}%"></div></div>'
                 f'<span class="num">{ui.fmt(s)}</span></div>')
    st.html(html or "Pilih minimal satu unit.")
with right, st.container(border=True, key="card-donut", height=470):
    ui.title("Proporsi Kategori Isu", "Distribusi skor valid B.1, B.2, dan B.3")
    cat = valid.groupby("category").score.sum().reindex(CATEGORIES, fill_value=0)
    total = int(cat.sum())
    fig = go.Figure(go.Pie(labels=CATEGORIES, values=cat.values if total else [0, 0, 0], hole=.68, sort=False,
                           textinfo="none", marker=dict(colors=ui.CAT_COLORS, line=dict(color="#fff", width=2))))
    fig.update_layout(height=225, showlegend=False, margin=dict(l=0, r=0, t=5, b=5),
                      annotations=[dict(text=f"TOTAL VALID<br><b>{ui.fmt(total)}</b>", showarrow=False,
                                        font=dict(size=14, color=ui.NAVY))])
    st.plotly_chart(fig, config={"displayModeBar": False})
    st.html("".join(
        f'<div class="leg"><span><i style="background:{c}"></i>{escape(k)}</span>'
        f'<span>{ui.fmt(v)} ({100 * v / max(total, 1):.1f}%)</span></div>'
        for (k, v), c in zip(cat.items(), ui.CAT_COLORS)))

with st.container(border=True, key="card-platform"):
    ui.title("Komparasi Platform: Instagram vs Facebook", "Perbandingan skor dan jumlah postingan terverifikasi per unit")
    g = valid.groupby(["unit", "platform"]).score.agg(["sum", "count"])
    peak = max(g["sum"].max() if len(g) else 0, 1)
    cards = ""
    for u in units:
        cards += f'<div class="pf"><b>{escape(u)}</b>'
        for p, color in (("Instagram", ui.BLUE), ("Facebook", "#E5A800")):
            s, n = (g.loc[(u, p), "sum"], g.loc[(u, p), "count"]) if (u, p) in g.index else (0, 0)
            cards += (f'<div class="r"><span>{p} · {n} post</span><span>{ui.fmt(s)} poin</span></div>'
                      f'<div class="track"><div class="fill" style="width:{100 * s / peak:.1f}%;background:{color}"></div></div>')
        cards += "</div>"
    st.html(f'<div class="grid3">{cards}</div>')

with st.container(border=True, key="card-table"):
    ui.title("Tabel Rekapitulasi Konten", "Filter berdasarkan status, kategori isu, atau kata kunci tautan dan unit")
    a, b, c = st.columns(3)
    status = a.selectbox("Status", ["Semua Status", "valid", "pending", "invalid_link", "wrong_category"], label_visibility="collapsed")
    kat = b.selectbox("Kategori", ["Semua Kategori", *CATEGORIES], label_visibility="collapsed")
    term = c.text_input("Cari", placeholder="Cari unit / URL...", label_visibility="collapsed").strip()
    t = df
    if status != "Semua Status":
        t = t[t.review_status == status]
    if kat != "Semua Kategori":
        t = t[t.category == kat]
    if term:
        t = t[t.unit.str.contains(term, case=False, regex=False) | t.url.str.contains(term, case=False, regex=False)]
    show = t[["publish_date", "unit", "platform", "account_type", "category", "url", "score", "review_status"]]
    show.columns = ["Tanggal", "Unit", "Platform", "Akun", "Kategori Isu", "Tautan (URL)", "Skor", "Status"]
    colors = {"valid": "background-color:#DCF5E7;color:#146C3A", "pending": "background-color:#FFF4B8;color:#6B5600"}
    bad = "background-color:#FCE0E1;color:#9B1216"
    st.dataframe(show.style.map(lambda v: colors.get(v, bad), subset=["Status"]), hide_index=True, height=430,
                 column_config={"Tautan (URL)": st.column_config.LinkColumn()})
    safe = show.copy()
    for col in safe.columns:
        safe[col] = safe[col].map(lambda v: "'" + v if isinstance(v, str) and v and v[0] in "=+-@" else v)
    x, y, _ = st.columns([1, 1.3, 3])
    x.download_button("Unduh CSV", safe.to_csv(index=False).encode("utf-8-sig"), "rekap_skoring_medsos.csv",
                      type="primary", width="stretch")
    if len(df):
        y.download_button("Unduh Excel multi-sheet",
                          build_report(df, df.publish_date.min(), df.publish_date.max()),
                          "rekap_skoring_medsos.xlsx", width="stretch")
