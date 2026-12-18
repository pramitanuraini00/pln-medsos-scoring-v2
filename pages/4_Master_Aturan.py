import streamlit as st
from sqlalchemy.exc import IntegrityError

from db import queries as q
from utils.import_workbook import read_workbook

if st.session_state.user["role"] != "admin_induk":
    st.stop()
t0, t1, t2, t3 = st.tabs(["Impor kertas kerja", "Bobot skor (TEMP)", "Kata kunci (AGSET)", "Akun pengguna"])


def save(table, df):
    try:
        q.save_table(table, df)
        st.success("Perubahan tersimpan.")
    except IntegrityError:
        st.error("Ada kombinasi yang dobel.")
    except ValueError as e:
        st.error(str(e))


with t1:
    ed = st.data_editor(q.get_table(q.scoring_rules), num_rows="dynamic", hide_index=True, key="rules",
        column_config={"id": None,
            "platform": st.column_config.SelectboxColumn(options=q.PLATFORMS, required=True),
            "account_type": st.column_config.SelectboxColumn("jenis akun", options=q.ACCOUNT_TYPES, required=True),
            "category": st.column_config.SelectboxColumn("kategori", options=q.CATEGORIES, required=True),
            "points": st.column_config.NumberColumn("poin", min_value=0, step=1, required=True)})
    a, b = st.columns([1, 5])
    if a.button("Simpan bobot", type="primary"):
        save(q.scoring_rules, ed)
    if b.button("Hitung ulang skor semua konten"):
        st.success(f"{q.recalculate_scores()} konten dihitung ulang.")
with t2:
    ed = st.data_editor(q.get_table(q.issue_keywords), num_rows="dynamic", hide_index=True, key="kw",
        column_config={"id": None,
            "category": st.column_config.SelectboxColumn("kategori", options=q.CATEGORIES, required=True),
            "keyword": st.column_config.TextColumn("kata kunci", required=True),
            "active": st.column_config.CheckboxColumn("aktif", default=True)})
    if st.button("Simpan kata kunci", type="primary"):
        save(q.issue_keywords, ed)
with t3:
    with st.form("user", clear_on_submit=True):
        name = st.text_input("Username")
        pw = st.text_input("Password (minimal 8 karakter)", type="password")
        role = st.selectbox("Role", ["admin_unit", "admin_induk"])
        unit = st.selectbox("Unit", q.UNITS)
        if st.form_submit_button("Buat atau reset akun"):
            if name.strip() and 8 <= len(pw.encode()) <= 72:
                q.upsert_user(name.strip(), pw, role, unit)
                st.success("Akun tersimpan.")
            else:
                st.error("Isi username dan password 8 sampai 72 karakter.")
with t0:
    st.write("Di Google Sheets, pilih File > Download > Microsoft Excel (.xlsx). Unggah filenya di sini.")
    f = st.file_uploader("File kertas kerja", type="xlsx")
    if f:
        rows, problems, kw = read_workbook(f)
        a, b, c_ = st.columns(3)
        a.metric("Baris siap impor", len(rows), border=True)
        b.metric("Baris bermasalah", len(problems), border=True)
        c_.metric("Kata kunci AGSET", sum(map(len, kw.values())), border=True)
        if len(rows):
            st.dataframe(rows, hide_index=True, height=280)
            status = st.radio("Status awal", ["pending", "valid"], horizontal=True,
                              help="Pilih valid jika kertas kerja ini sudah diverifikasi.")
            if st.button(f"Impor {len(rows)} baris", type="primary"):
                saved, dup = q.import_rows(rows, status)
                st.success(f"{saved} baris tersimpan. {dup} tautan ganda dilewati. Pilih periode di sidebar untuk melihat hasil.")
        if len(problems):
            with st.expander("Lihat baris bermasalah"):
                st.dataframe(problems, hide_index=True)
        if all(kw.values()):
            with st.expander("Lihat kata kunci dari AGSET kolom I, J, K"):
                st.json(kw)
            if st.button("Ganti kata kunci dengan isi AGSET"):
                q.replace_keywords(kw)
                st.success("Kata kunci diperbarui.")
