import streamlit as st
import pandas as pd
from datetime import date,timedelta
from db import queries as q
from core import auth
if not st.session_state.get("user"): auth.halaman_login(); st.stop()
auth.sidebar_user()
st.title("📄 Laporan Konten")
units=q.list_units(only_active=False)
names=["Semua unit"]+[u["nama"] for u in units]
c1,c2,c3=st.columns(3)
selected=c1.selectbox("Unit",names)
start=c2.date_input("Dari tanggal",date.today()-timedelta(days=30))
end=c3.date_input("Sampai tanggal",date.today())
uid=next((u["id"] for u in units if u["nama"]==selected),None)
rows=q.list_contents(unit_id=uid,start=start.isoformat(),end=end.isoformat())
df=pd.DataFrame(rows)
if not df.empty:
    st.metric("Jumlah konten",len(df))
    st.metric("Total skor valid",round(df.loc[df.status=="valid","skor"].sum(),2))
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.download_button("Unduh CSV",df.to_csv(index=False).encode("utf-8-sig"),
                       f"laporan_medsos_{date.today().isoformat()}.csv","text/csv")
    try:
        import io
        buffer=io.BytesIO()
        with pd.ExcelWriter(buffer,engine="openpyxl") as writer: df.to_excel(writer,index=False,sheet_name="Laporan")
        st.download_button("Unduh Excel",buffer.getvalue(),f"laporan_medsos_{date.today().isoformat()}.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception as e: st.warning(f"Ekspor Excel belum tersedia: {e}")
else: st.info("Tidak ada data pada periode yang dipilih.")
