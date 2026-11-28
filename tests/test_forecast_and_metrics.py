import json

import numpy as np
import pandas as pd
import pytest

from src.evaluation import FAMILIES
from src.features import FEATURES, KEY
from src.forecast import forecast, load_product, predict_rate, rank
from src.preprocessing import OUT, read_raw


@pytest.fixture(scope="module")
def raw():
    return read_raw()


@pytest.fixture(scope="module")
def replay():
    return pd.read_csv(OUT / "replay_inputs.csv", dtype={"day_of_week": "int32"},
                       parse_dates=["issue_time","observed_at","prev_observed_at","target_time"])


def test_frozen_model_with_and_without_future(raw, replay):
    product = load_product()
    predictions = pd.read_csv(OUT / "test_predictions.csv", parse_dates=["issue_time"])
    inputs_only = replay.merge(predictions[KEY], how="left", on=KEY, indicator=True).query("_merge == 'left_only'")
    assert len(inputs_only) == 134
    t = inputs_only.iloc[0].issue_time
    ids = product[0]["eligible_ids"]
    result, status = forecast(raw, t, ids, product)
    cut, cut_status = forecast(raw.loc[raw.LastUpdated <= t], t, ids, product)
    pd.testing.assert_frame_equal(result, cut)
    pd.testing.assert_frame_equal(status, cut_status)
    assert inputs_only.iloc[0].parking_id in result.parking_id.values
    expected = replay.loc[replay.issue_time.eq(t)].set_index("parking_id").sort_index()
    cols = [f for f in FEATURES if f != "parking_id"]
    pd.testing.assert_frame_equal(result.set_index("parking_id").sort_index()[cols], expected[cols])
    assert len(result) + len(status) == len(ids)


def test_reload_and_export_parity(replay):
    meta, model = load_product()
    rates = predict_rate(model, replay)
    np.testing.assert_array_equal(rates, predict_rate(load_product()[1], replay))
    actual = pd.read_csv(OUT / "test_predictions.csv", parse_dates=["issue_time"])
    pairs = actual.merge(replay[KEY].assign(rate=rates), on=KEY, validate="one_to_one")
    assert len(pairs) == len(actual)
    np.testing.assert_allclose(pairs.rate, pairs[meta["product"]+"_rate"], rtol=0, atol=1e-12)
    assert ((rates >= 0) & (rates <= 1)).all()


def test_persistence_and_invalid_inputs(tmp_path, raw, replay):
    row = replay.iloc[0]
    meta = {"kind": "persistence", "features": FEATURES, "eligible_ids": [row.parking_id]}
    (tmp_path/"model_metadata.json").write_text(json.dumps(meta))
    product = load_product(tmp_path)
    valid, rejected = forecast(raw, row.issue_time, [row.parking_id, "unknown"], product)
    assert valid.predicted_rate.item() == pytest.approx(row.occupancy_rate)
    assert rejected.parking_id.tolist() == ["unknown"]
    invalid = raw.loc[raw.LastUpdated <= row.issue_time].copy()
    invalid["Occupancy"] = invalid.Capacity + 1
    result, status = forecast(invalid, row.issue_time, [row.parking_id], product)
    assert result.empty and status.parking_id.tolist() == [row.parking_id]
    with pytest.raises(ValueError):
        forecast(raw, row.issue_time + pd.Timedelta(1, unit="min"), [row.parking_id], product)
    stale_history = raw.loc[raw.LastUpdated < row.issue_time - pd.Timedelta(15, unit="min")]
    result, status = forecast(stale_history, row.issue_time, [row.parking_id], product)
    assert result.empty and status.parking_id.tolist() == [row.parking_id]


def test_ranking():
    rows = pd.DataFrame({"parking_id": ["Z","Y","C","A","B"], "capacity":[10,20,10,10,10]})
    rates = np.array([0.0,.5,.5,.5,.49])
    actual = rank(rows, rates)
    assert actual.parking_id.tolist() == ["Z","Y","B","A","C"]
    assert actual.free_slots.between(0, actual.capacity).all()


@pytest.mark.parametrize("split", ["validation","test"])
def test_independent_metrics(split):
    p = pd.read_csv(OUT / f"{split}_predictions.csv")
    scores = pd.read_csv(OUT / f"{split}_metrics.csv").set_index("model")
    locations = pd.read_csv(OUT / f"{split}_metrics_by_id.csv").set_index(["model","parking_id"])
    assert not p.duplicated(KEY).any()
    for family in FAMILIES:
        rate = p[family+"_rate"]
        slots = p[family+"_slots"]
        assert rate.between(0, 1).all() and slots.between(0, p.capacity).all()
        np.testing.assert_allclose(slots, p.capacity*(1-rate), atol=1e-9)
        residual = slots - (p.capacity-p.target_occupancy)
        ratio_error = rate - p.target_occupancy/p.capacity
        means = residual.abs().groupby(p.parking_id).mean()
        np.testing.assert_allclose(means, locations.loc[family].loc[means.index].mae_slots)
        expected = [residual.abs().mean(), np.sqrt((residual**2).mean()), ratio_error.abs().mean(),
                    np.sqrt((ratio_error**2).mean()), means.mean()]
        np.testing.assert_allclose(scores.loc[family, ["mae_slots","rmse_slots","mae_rate","rmse_rate","macro_mae_slots"]].astype(float), expected)
        assert scores.loc[family, "samples"] == len(p)


def test_frozen_validation_selection():
    decision = json.loads((OUT / "selection.json").read_text())
    grid = pd.read_csv(OUT / "validation_grid.csv").sort_values(decision["rule"])
    assert len(grid) == 8 and grid.iloc[0].model == decision["product"]
    for _, best in grid.drop_duplicates("model").iterrows():
        assert decision["configs"][best.model] == json.loads(best.params)
