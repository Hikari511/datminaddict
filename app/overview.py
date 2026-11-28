import plotly.graph_objects as go
import streamlit as st

from app import data
from app.ui import TEAL, date_id, hero, metrics, number, plot


def show():
    meta = data.document("model_metadata.json")
    audit = data.document("data_audit.json")
    rows = data.replay()
    raw = data.raw()
    product = meta["product"]
    score = data.csv("test_metrics.csv").set_index("model").loc[product]
    coverage = data.csv("coverage.csv").set_index("split").loc["test"]
    horizon = (rows.target_time - rows.issue_time).iloc[0].total_seconds() / 60
    hero(f"BIRMINGHAM  /  REPLAY HISTORIS {raw.LastUpdated.min().year}", "ParkWise",
         "Prediksi ketersediaan slot parkir dan bandingkan alternatif ID berdasarkan riwayat okupansi Birmingham.")
    metrics([("ID parkir eligible", number(len(meta["eligible_ids"]))), ("Horizon prediksi", f"{horizon:.0f} menit"),
             ("Model terpilih", product), ("MAE test · slot", number(score.mae_slots, 3))])
    left, right = st.columns([1.55, 1])
    with left.container(border=True):
        st.subheader("Profil okupansi replay")
        st.caption("Rerata rasio okupansi pada waktu prediksi · seluruh input valid periode test.")
        curve = rows.groupby(rows.issue_time.dt.strftime("%H:%M")).occupancy_rate.mean()
        fig = go.Figure(go.Scatter(x=curve.index, y=curve, mode="lines+markers", fill="tozeroy",
                                    fillcolor="rgba(13,148,136,.12)", line=dict(color=TEAL,width=3),
                                    hovertemplate="%{x} · %{y:.1%}<extra></extra>"))
        fig.update_xaxes(title="Jam lokal", nticks=5)
        fig.update_yaxes(tickformat=".0%", rangemode="tozero")
        plot(fig, 270)
    with right.container(border=True):
        st.subheader("Cakupan dataset")
        st.write("UCI Parking Birmingham")
        st.write(f"{date_id(raw.LastUpdated.min())} – {date_id(raw.LastUpdated.max())}")
        st.markdown(f"**{number(audit['raw_rows'])}** observasi mentah · **{number(audit['raw_ids'])}** ID dataset")
        st.markdown(f"**{number(coverage.inputs)}** snapshot test dapat diprediksi, termasuk **{number(coverage.input_only)}** tanpa label.")
        st.caption("Sumber data historis Birmingham City Council. Waktu mengikuti jam lokal pada CSV.")
    st.subheader("Menggunakan ParkWise")
    st.write("Buka Prediksi & Rekomendasi, pilih waktu dan ID yang ingin dibandingkan. Model memakai dua observasi historis untuk memperkirakan slot kosong saat target. Gunakan Analitik untuk menelusuri pola okupansi dan Evaluasi untuk memeriksa galat model.")
