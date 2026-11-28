import pandas as pd
import pytest

from src.features import FEATURES, TEST_START, attach_labels, build_inputs, eligible_from_train, prepare, split_name
from src.preprocessing import COLUMNS, ROOT, STEP, TOLERANCE, build_grid, clean, read_raw


@pytest.fixture(scope="module")
def data():
    return prepare()


def test_integrity_and_coverage(data):
    raw = data.raw
    unique = raw.drop_duplicates()
    assert (len(raw), len(unique), len(data.clean)) == (35717, 35501, 35116)
    assert (unique.Occupancy.lt(0).sum(), unique.Occupancy.gt(unique.Capacity).sum()) == (12, 373)
    assert len(data.eligible) == 28
    counts = data.labelled.groupby(["parking_id", "split"]).size().unstack()
    expected = pd.read_csv(ROOT / "outputs/audit_counts_by_id.csv", index_col=0)
    pd.testing.assert_frame_equal(counts, expected, check_names=False)
    assert counts.sum().to_dict() == {"train": 20275, "validation": 3274, "test": 5322}
    assert data.inputs.groupby("split").size().to_dict() == {"train": 20639, "validation": 3406, "test": 5456}


def test_label_and_lag_provenance(data):
    rows = data.labelled
    assert (rows.target_time - rows.issue_time).eq(STEP).all()
    for source, bound in [(rows.observed_at, rows.issue_time), (rows.prev_observed_at, rows.issue_time - STEP),
                          (rows.target_observed_at, rows.target_time)]:
        assert (bound - source).between(pd.Timedelta(0), TOLERANCE).all()
        assert source.dt.normalize().eq(rows.issue_time.dt.normalize()).all()
    assert rows.target_observed_at.gt(rows.issue_time).all()
    assert not rows.duplicated(["parking_id", "issue_time"]).any()
    source = data.clean.set_index(["parking_id", "observed_at"]).occupancy
    for times, rates in [(rows.observed_at, rows.occupancy_rate), (rows.prev_observed_at, rows.lag_1_rate),
                         (rows.target_observed_at, rows.target_rate)]:
        observed = source.reindex(pd.MultiIndex.from_arrays([rows.parking_id, times])).to_numpy()
        assert (observed / rows.capacity == rates).all()


def test_split_and_eligibility(data):
    dates = pd.Series(pd.to_datetime(["2016-11-24", "2016-11-25", "2016-12-05", "2016-12-06"]))
    assert split_name(dates).tolist() == ["train", "validation", "validation", "test"]
    all_labels = attach_labels(build_inputs(data.grid), data.grid)
    train = all_labels.loc[split_name(all_labels.target_time).eq("train")]
    assert eligible_from_train(train) == data.eligible
    assert set(data.raw.SystemCodeNumber) - set(data.eligible) == {"NIA North", "BHMBRTARC01"}
    with pytest.raises(ValueError):
        eligible_from_train(all_labels)


def test_inputs_do_not_require_labels(data):
    replay = data.inputs.loc[data.inputs.target_time.ge(TEST_START)]
    labelled = data.labelled.loc[data.labelled.target_time.ge(TEST_START)]
    key = ["parking_id", "issue_time"]
    x = replay.set_index(key)
    y = labelled.set_index(key)
    assert len(x.index.difference(y.index)) == 134
    cols = [f for f in FEATURES if f != "parking_id"]
    pd.testing.assert_frame_equal(x.loc[y.index, cols], y[cols])
    assert len(replay.columns.intersection(["target_observed_at", "target_occupancy", "target_rate"])) == 0


def test_boundaries_and_isolation():
    def obs(k, date, clock, value):
        return (k, 20, value, f"{date} {clock}")
    records = [obs("A", "2016-11-01", "07:50:00", 1), obs("A", "2016-11-01", "08:20:00", 2),
               obs("A", "2016-11-01", "08:35:01", 3), obs("B", "2016-11-01", "07:49:59", 4),
               obs("B", "2016-11-01", "08:35:00", 5), obs("A", "2016-11-02", "08:35:00", 6)]
    grid = build_grid(clean(pd.DataFrame(records, columns=COLUMNS)))
    inputs = build_inputs(grid)
    assert inputs.parking_id.tolist() == ["A"]
    assert inputs.issue_time.tolist() == [pd.Timestamp("2016-11-01 08:35")]
    assert inputs.iloc[0].lag_1_rate == .05 and inputs.iloc[0].occupancy_rate == .10
    assert attach_labels(inputs, grid).empty


def test_corrupt_source_and_conflicting_keys(tmp_path):
    path = tmp_path / "dataset.csv"
    path.write_text(",".join(COLUMNS))
    with pytest.raises(ValueError, match="Hash"):
        read_raw(path)
    rows = [("A", 20, value, "2016-11-01 08:05") for value in (1, 2)]
    with pytest.raises(ValueError, match="Konflik"):
        clean(pd.DataFrame(rows, columns=COLUMNS))
