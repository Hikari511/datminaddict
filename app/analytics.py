import pandas as pd
import plotly.express as px
import streamlit as st

from app import data
from app.ui import DAYS, NAVY, TEAL, metrics, number, plot


def show():
    st.title("Analitik data")
    st.write("Telusuri pola okupansi dan kelengkapan pengamatan menurut periode dan ID parkir.")
    periods = {"Train · EDA pengembangan":"train","Validasi · retrospektif":"validation","Test · retrospektif":"test"}
    cols = st.columns(2)
    segment = cols[0].selectbox("Periode analisis", periods)
    source, grid, samples, start, end = data.analytics(periods[segment])
    bounds = cols[1].date_input("Rentang tanggal", (start,end), min_value=start, max_value=end,
                                format="DD/MM/YYYY", key=f"dates_{periods[segment]}")
    eligible = data.document("model_metadata.json")["eligible_ids"]
    ids = st.multiselect("Batasi ke ID tertentu", eligible, placeholder="Semua ID eligible")
    selected = ids or eligible
    if len(bounds) != 2:
        st.info("Lengkapi tanggal awal dan akhir.")
        return
    def subset(rows, id_col, time_col):
        return rows.loc[rows[id_col].isin(selected) & rows[time_col].dt.date.between(*bounds)].copy()
    s = subset(samples,"parking_id","issue_time")
    g = subset(grid,"parking_id","issue_time")
    r = subset(source,"SystemCodeNumber","LastUpdated")
    points_per_day = grid.issue_time.dt.time.nunique()
    total = ((bounds[1]-bounds[0]).days+1)*len(selected)*points_per_day
    unique = r.drop_duplicates()
    invalid = (~unique.Occupancy.between(0,unique.Capacity)).sum()
    metrics([("Sampel berlabel", number(len(s))),("Titik grid hilang", number(total-g.observed_at.count())),
             ("Duplikat identik",number(len(r)-len(unique))),("Okupansi invalid",number(invalid))])
    st.caption(f"Grid kalender mencakup {number(total)} titik yang diharapkan. Anomali okupansi dihitung sesudah deduplikasi. Grafik memakai okupansi saat prediksi pada sampel berlabel.")
    if s.empty:
        st.info("Belum ada sampel berlabel untuk kombinasi filter ini.")
        return
    s["Tanggal"] = s.issue_time.dt.normalize()
    s["Jam"] = s.issue_time.dt.strftime("%H:%M")
    s["Jenis hari"] = s.is_weekend.map({0:"Hari kerja",1:"Akhir pekan"})
    s["Okupansi (%)"] = 100*s.occupancy_rate
    trend = s.groupby("Tanggal")["Okupansi (%)"].mean().reindex(pd.date_range(*bounds)).rename_axis("Tanggal").reset_index()
    st.subheader("Tren okupansi harian")
    plot(px.line(trend,x="Tanggal",y="Okupansi (%)", markers=True, color_discrete_sequence=[TEAL]),270)
    c1,c2 = st.columns(2)
    with c1:
        st.subheader("Profil jam dan jenis hari")
        means = s.groupby(["Jam","Jenis hari"],as_index=False)["Okupansi (%)"].mean()
        plot(px.line(means,x="Jam",y="Okupansi (%)",color="Jenis hari",markers=True,
                     color_discrete_sequence=[TEAL,NAVY]).update_xaxes(nticks=5))
    with c2:
        st.subheader("Okupansi menurut hari dan jam")
        pivot = s.pivot_table(index="day_of_week",columns="Jam",values="Okupansi (%)").reindex(range(7))
        pivot.index = DAYS
        plot(px.imshow(pivot,aspect="auto",zmin=0,zmax=100,color_continuous_scale=["#e8f5f1",TEAL,NAVY],
                       labels=dict(x="Jam",y="Hari",color="%")).update_xaxes(nticks=5))
    st.subheader("Distribusi dan perbandingan ID")
    c1,c2 = st.columns(2)
    with c1:
        plot(px.histogram(s,x="Okupansi (%)",nbins=30,color_discrete_sequence=[TEAL]).update_yaxes(title="Jumlah sampel"))
    with c2:
        values = s.groupby("parking_id",as_index=False)["Okupansi (%)"].median().sort_values("Okupansi (%)",ascending=False)
        st.dataframe(values.rename(columns={"parking_id":"ID parkir","Okupansi (%)":"Median okupansi (%)"}),
                     hide_index=True,width="stretch")
