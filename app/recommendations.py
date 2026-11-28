import streamlit as st

from app import data
from app.ui import date_id, metrics, number
from src.forecast import forecast
from src.preprocessing import STEP


def show():
    st.title("Prediksi & Rekomendasi")
    st.write("Pilih waktu pada arsip Birmingham 2016 untuk membandingkan estimasi slot kosong saat kedatangan.")
    replay = data.replay()
    first = data.default_time(replay)
    meta = data.document("model_metadata.json")
    with st.container(border=True):
        left, right = st.columns(2)
        dates = sorted(replay.issue_time.dt.date.unique())
        day = left.selectbox("Tanggal replay", dates, index=dates.index(first.date()), format_func=date_id)
        daily = replay.loc[replay.issue_time.dt.date.eq(day)]
        times = sorted(daily.issue_time.unique())
        t = right.selectbox("Waktu prediksi · lokal", times, index=times.index(data.default_time(daily)),
                            format_func=lambda x:x.strftime("%H:%M"))
        available = daily.loc[daily.issue_time.eq(t)].sort_values("parking_id")
        ids = st.multiselect("ID parkir yang dibandingkan", meta["eligible_ids"],
                             default=available.parking_id.head(3).tolist(), key="selected_ids")
        st.caption(f"{len(available)} ID memiliki input valid pada waktu ini. Hasil diperbarui setiap kali pilihan berubah.")
    if not ids:
        st.info("Pilih sedikitnya satu ID parkir untuk melihat prediksi.")
        return
    ranked, rejected = forecast(data.raw(), t, ids, data.product())
    if not ranked.empty:
        first_row = ranked.iloc[0]
        st.subheader("Rekomendasi pada " + first_row.target_time.strftime("%H:%M"))
        metrics([("ID peringkat pertama", first_row.parking_id),
                 ("Estimasi slot kosong", number(first_row.free_slots)), ("Estimasi keterisian", number(first_row.predicted_rate*100,1)+"%")])
        display = ranked[["parking_id","capacity","free_slots","predicted_rate"]].copy()
        display.insert(0, "Peringkat", range(1,len(display)+1))
        display["Terisi (slot)"] = (display.capacity * display.predicted_rate).round().astype(int)
        display["Keterisian (%)"] = (100*display.pop("predicted_rate")).round(1)
        display["free_slots"] = display.free_slots.round().astype(int)
        display["capacity"] = display.capacity.astype(int)
        st.dataframe(display.rename(columns={"parking_id":"ID parkir","capacity":"Kapasitas","free_slots":"Kosong (slot)"}),
                     hide_index=True, width="stretch")
        st.caption("Urutan memakai estimasi slot kosong, lalu rasio kosong, kemudian ID. Pembulatan hanya untuk tampilan.")
        with st.expander("Waktu sumber dan usia observasi"):
            sources = ranked[["parking_id","observed_at","prev_observed_at"]].copy()
            sources["Usia saat prediksi (menit)"] = ((t-sources.observed_at).dt.total_seconds()/60).round(2)
            sources["Usia pada grid lag (menit)"] = ((t-STEP-sources.prev_observed_at).dt.total_seconds()/60).round(2)
            for col in ["observed_at","prev_observed_at"]:
                sources[col] = sources[col].dt.strftime("%H:%M:%S")
            st.dataframe(sources.rename(columns={"parking_id":"ID parkir","observed_at":"Sumber saat ini",
                                                  "prev_observed_at":"Sumber lag"}), hide_index=True, width="stretch")
        st.caption(f"{meta['product']} · {date_id(t)} · waktu prediksi {t:%H:%M} · target {first_row.target_time:%H:%M}")
    if not rejected.empty:
        st.warning("Input tidak mencukupi untuk sebagian atau seluruh ID pilihan.")
        st.dataframe(rejected.rename(columns={"parking_id":"ID parkir","reason":"Alasan"}), hide_index=True, width="stretch")
    st.info("Estimasi dapat berbeda dari kondisi aktual. Bandingkan hanya ID yang Anda anggap sebagai alternatif parkir.")
