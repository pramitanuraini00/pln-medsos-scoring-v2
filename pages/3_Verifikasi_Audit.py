import time
from datetime import date

import streamlit as st

from db import queries as q
from utils.url_validator import audit_keywords, check_link

if st.session_state.user["role"] != "admin_induk":
    st.stop()
review, checker = st.tabs(["Kurasi konten", "Bulk link checker"])
units = q.unit_map()
STAT = ["pending", "valid", "invalid_link", "wrong_category"]

with review:
    c1, c2 = st.columns(2)
    unit = c1.selectbox("Unit", ["Semua", *units])
    stats = c2.multiselect("Status", STAT, ["pending"])
    df = q.get_posts(unit_id=units.get(unit), status=stats or None)
    view = df[["id", "unit", "publish_date", "platform", "title", "url", "link_status",
               "audit_result", "category", "review_status", "review_note"]].reset_index(drop=True)
    view["review_note"] = view["review_note"].fillna("")
    edited = st.data_editor(view, hide_index=True, key=f"rv-{unit}-{stats}",
        disabled=["id", "unit", "publish_date", "platform", "title", "url", "link_status", "audit_result"],
        column_config={"url": st.column_config.LinkColumn("tautan"),
            "category": st.column_config.SelectboxColumn("kategori", options=q.CATEGORIES, required=True),
            "review_status": st.column_config.SelectboxColumn("status", options=STAT, required=True),
            "review_note": st.column_config.TextColumn("catatan revisi")})
    if st.button("Simpan keputusan", type="primary", disabled=view.empty):
        n = 0
        for old, new in zip(view.to_dict("records"), edited.to_dict("records")):
            keys = ("category", "review_status", "review_note")
            if any(old[k] != new[k] for k in keys):
                q.review_post(int(new["id"]), new["review_status"], new["category"], new["review_note"])
                n += 1
        st.success(f"{n} konten diperbarui.")

with checker:
    c1, c2, c3 = st.columns(3)
    start = c1.date_input("Awal periode laporan", date(2026, 1, 1))
    end = c2.date_input("Akhir periode laporan", date.today())
    limit = c3.number_input("Maksimal tautan per proses", 1, 2000, 100)
    target = q.get_posts(status=["pending", "valid"]).sort_values(
        "checked_at", na_position="first").head(int(limit))
    st.write(f"{len(target)} tautan siap dicek. Sistem mendahulukan tautan yang belum pernah dicek.")
    if st.button("Jalankan pengecekan", type="primary", disabled=target.empty):
        bar, kw = st.progress(0.0), q.keywords_by_category()
        for i, r in enumerate(target.itertuples(), 1):
            res = check_link(r.url, start, end, r.publish_date)
            audit = audit_keywords(f"{r.title} {res['caption']}", r.category, kw)
            q.save_check(int(r.id), res, audit)
            bar.progress(i / len(target), text=f"{i}/{len(target)} {res['status']}")
            time.sleep(1.5)
        st.success("Selesai. Lihat kolom link_status dan audit_result di tab Kurasi.")
