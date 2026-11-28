import pandas as pd
import plotly.express as px
import streamlit as st

from app import data
from app.ui import NAVY, TEAL, date_id, metrics, number, plot

SCORES = {"model":"Model","samples":"Sampel","mae_slots":"MAE slot","rmse_slots":"RMSE slot",
          "mae_rate":"MAE rasio","rmse_rate":"RMSE rasio","macro_mae_slots":"MAE makro slot"}


def show():
    st.title("Evaluasi model")
    meta = data.document("model_metadata.json")
    product = meta["product"]
    st.write(f"{product} dipilih berdasarkan MAE slot validasi. Evaluasi test memakai keputusan model yang telah dibekukan.")
    labels = {"validation":"Validasi","test":"Test"}
    scores = pd.concat([data.csv(f"{s}_metrics.csv").assign(Periode=name) for s,name in labels.items()])
    test = scores.loc[scores.Periode.eq("Test")].set_index("model")
    chosen = test.loc[product]
    metrics([("MAE test · slot",number(chosen.mae_slots,3)),("RMSE test · slot",number(chosen.rmse_slots,3)),
             ("MAE test · rasio",number(chosen.mae_rate,5))])
    st.subheader("Perbandingan empat metode")
    plot(px.bar(scores,x="model",y="mae_slots",color="Periode",barmode="group",
                labels={"mae_slots":"MAE slot kosong","model":"Model"},color_discrete_sequence=[NAVY,TEAL]),270)
    st.dataframe(scores[["Periode",*SCORES]].rename(columns=SCORES), hide_index=True,width="stretch")
    gap = abs(chosen.mae_slots - test.loc["RandomForest","mae_slots"])
    st.caption(f"Selisih MAE test {product} dan Random Forest hanya {number(gap,3)} slot. Signifikansi statistik belum diuji. Metrik rasio memakai satuan proporsi 0–1.")
    st.subheader("Aktual, prediksi, dan galat")
    c1,c2,c3 = st.columns(3)
    split = c1.selectbox("Periode evaluasi",["test","validation"],format_func=labels.get)
    p = data.csv(f"{split}_predictions.csv")
    key = c2.selectbox("ID evaluasi",sorted(p.parking_id.unique()))
    group = p.loc[p.parking_id.eq(key)]
    day = c3.selectbox("Tanggal target", sorted(group.target_time.dt.date.unique()),format_func=date_id)
    rows = group.loc[group.target_time.dt.date.eq(day)].sort_values("target_time")
    col = product+"_slots"
    series = rows.rename(columns={"actual_slots":"Aktual",col:product}).melt(
        id_vars="target_time",value_vars=["Aktual",product],var_name="Seri",value_name="Slot kosong")
    plot(px.line(series,x="target_time",y="Slot kosong",color="Seri",markers=True,
                 labels={"target_time":"Waktu target"},color_discrete_sequence=[NAVY,TEAL]),280)
    residual = p[col]-p.actual_slots
    bias = residual.mean()
    st.markdown(f"Pada seluruh **{number(len(p))}** sampel {labels[split].lower()}, {product} rata-rata "
                f"**{'melebihkan' if bias >= 0 else 'merendahkan'} slot kosong sebesar {number(abs(bias),3)} slot**.")
    plot(px.histogram(x=residual,nbins=50,labels={"x":"Residual slot kosong (prediksi − aktual)"},
                      color_discrete_sequence=[TEAL]).update_yaxes(title="Jumlah sampel"),240)
    with st.expander("Performa per ID dan cakupan evaluasi"):
        table = data.csv(f"{split}_metrics_by_id.csv")
        st.dataframe(table.loc[table.parking_id.eq(key),list(SCORES)].rename(columns=SCORES),hide_index=True,width="stretch")
        st.dataframe(data.csv("coverage.csv").rename(columns={"split":"Split","inputs":"Input valid","ids":"ID",
                     "labelled":"Berlabel","input_only":"Tanpa label","days":"Hari"}),hide_index=True,width="stretch")
    with st.expander("Konfigurasi dan kepentingan fitur"):
        st.write(f"Konfigurasi terpilih pada validasi · {product}")
        st.json({**meta["configs"][product], **(meta["xgboost_fixed"] if product=="XGBoost" else {}),
                 "random_state":meta["seed"],"n_jobs":meta["n_jobs"]})
        imp = data.csv("feature_importance.csv")
        top = imp.loc[imp.model.eq(product)].nlargest(8,"importance").sort_values("importance")
        if not top.empty:
            plot(px.bar(top,x="importance",y="feature",orientation="h",labels={"importance":"Kepentingan relatif","feature":"Fitur"},
                        color_discrete_sequence=[TEAL]))
        st.caption("Kepentingan fitur menggambarkan penggunaan fitur oleh model. Korelasi antarfitur membatasi interpretasi sebab-akibat.")
    st.caption("Evaluasi mencakup periode historis terbatas dan pasangan berlabel. Target menggunakan observasi valid terakhir dalam toleransi 15 menit pada waktu target.")
