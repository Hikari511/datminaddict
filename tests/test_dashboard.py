"""Uji antarmuka terhadap engine dan artefak nyata. Tidak melakukan training."""
from datetime import date
from hashlib import sha256
import json

import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest

from app import data
from app.ui import number
from src.forecast import forecast, load_product
from src.preprocessing import OUT, ROOT, read_raw


def page(name):
    at = AppTest.from_file(str(ROOT / "app/streamlit_app.py"), default_timeout=30).run()
    at.radio(key="page").set_value(name).run()
    assert not at.exception and not at.error
    return at


def test_phase2_artifacts_unchanged():
    before = json.loads((ROOT / "docs/phase2_sha256.json").read_text(encoding="utf-8"))
    for name, digest in before.items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest, name


def test_overview_reads_experiment():
    at = page("Ringkasan")
    product = load_product()[0]
    score = pd.read_csv(OUT / "test_metrics.csv").set_index("model").loc[product["product"]]
    assert [m.value for m in at.metric] == [number(len(product["eligible_ids"])), "30 menit",
                                            product["product"], number(score.mae_slots,3)]


def test_every_snapshot_available_through_engine():
    inputs = data.replay()
    assert len(inputs) == 5456 and not inputs.duplicated(["issue_time","parking_id"]).any()
    source, product = read_raw(), load_product()
    labels = pd.read_csv(OUT / "test_predictions.csv",parse_dates=["issue_time"])
    without_label = 0
    for t, group in inputs.groupby("issue_time"):
        past = source.loc[source.LastUpdated.between(t.normalize(),t)]
        ranked, rejected = forecast(past,t,group.parking_id,product)
        assert rejected.empty and set(ranked.parking_id) == set(group.parking_id)
        joined = ranked.merge(labels.loc[labels.issue_time.eq(t)],on="parking_id",how="left",validate="one_to_one")
        col = product[0]["product"] + "_slots"
        known = joined[col].notna()
        np.testing.assert_allclose(joined.loc[known,"free_slots"],joined.loc[known,col],atol=1e-8,rtol=0)
        without_label += (~known).sum()
    assert without_label == 134


def test_forecast_screen_uses_past_only_and_preserves_ranking(monkeypatch):
    at = page("Prediksi & Rekomendasi")
    t = pd.Timestamp("2016-12-06 08:35")
    at.selectbox[0].set_value(t.date()).run()
    at.selectbox[1].set_value(t).run()
    ids = ["BHMNCPPLS01","BHMBCCMKT01","BHMBCCPST01"]
    at.multiselect[0].set_value(ids).run()
    full = read_raw()
    expected, _ = forecast(full,t,ids,load_product())
    assert "BHMNCPPLS01" in expected.parking_id.tolist()
    def no_evaluation(name):
        raise AssertionError(f"Tabel evaluasi diakses pada halaman prediksi: {name}")
    inputs = data.replay()
    monkeypatch.setattr(data,"replay",lambda: inputs)
    monkeypatch.setattr(data,"csv",no_evaluation)
    monkeypatch.setattr(data,"raw",lambda: full.loc[full.LastUpdated.le(t)])
    at.run()
    assert not at.exception and not at.error
    ranked = at.dataframe[0].value
    assert ranked["ID parkir"].tolist() == expected.parking_id.tolist()
    assert ranked["Kosong (slot)"].tolist() == expected.free_slots.round().astype(int).tolist()
    monkeypatch.setattr(data,"raw",lambda: full.loc[full.LastUpdated.lt(t-pd.Timedelta(15,unit="min"))])
    at.run()
    assert at.warning and set(at.dataframe[0].value["ID parkir"]) == set(ids)
    at.multiselect[0].set_value([]).run()
    assert at.info and not at.dataframe


def test_forecast_missing_bundle(monkeypatch):
    at = page("Prediksi & Rekomendasi")
    def missing():
        raise FileNotFoundError(2,"missing","model.joblib")
    monkeypatch.setattr(data,"product",missing)
    at.run()
    assert not at.exception and "model.joblib" in at.error[0].value


def test_analytics_train_and_retrospective_filters():
    at = page("Analitik Data")
    assert at.metric[0].value == "20.275"
    at.selectbox[0].set_value("Test · retrospektif").run()
    assert at.metric[0].value == "5.322"
    at.multiselect[0].set_value(["BHMNCPPLS01"]).run()
    at.date_input[0].set_value((date(2016,12,6),date(2016,12,6))).run()
    p = pd.read_csv(OUT/"test_predictions.csv",parse_dates=["issue_time"])
    assert at.metric[0].value == number((p.parking_id.eq("BHMNCPPLS01") & p.issue_time.dt.date.eq(date(2016,12,6))).sum())
    assert not at.error and not at.exception


def test_performance_tables_match_csv():
    at = page("Evaluasi Model")
    table = at.dataframe[0].value
    for split,name in [("test","Test"),("validation","Validasi")]:
        ref = pd.read_csv(OUT / f"{split}_metrics.csv").set_index("model").sort_index()
        actual = table.loc[table.Periode.eq(name)].set_index("Model").sort_index()
        assert actual.index.tolist() == ref.index.tolist()
        np.testing.assert_allclose(actual.drop(columns="Periode"),ref[["samples","mae_slots","rmse_slots","mae_rate","rmse_rate","macro_mae_slots"]])
    at.selectbox[0].set_value("validation").run()
    assert not at.exception and not at.error
