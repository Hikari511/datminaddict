"""Validasi sumber dan pencocokan satu arah pada grid lokal Birmingham."""
from pathlib import Path
import hashlib

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/dataset.csv"
OUT = ROOT / "outputs"
SHA256 = "f1e28b9c697769a1a05cd20148241b60b1a73fee4907611163efc6fd9d12770a"
COLUMNS = ["SystemCodeNumber", "Capacity", "Occupancy", "LastUpdated"]
STEP = pd.Timedelta(30, unit="min")
TOLERANCE = STEP / 2


def read_raw(path=DATA):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Hash dataset berbeda dari sumber teraudit")
    raw = pd.read_csv(path)
    if list(raw.columns) != COLUMNS or raw.isna().any().any():
        raise ValueError("Skema atau kelengkapan CSV tidak sesuai")
    raw["LastUpdated"] = pd.to_datetime(raw.LastUpdated, errors="raise")
    return raw


def clean(raw):
    data = raw[COLUMNS].drop_duplicates().copy()
    data["LastUpdated"] = pd.to_datetime(data.LastUpdated, errors="raise")
    if data.duplicated(["SystemCodeNumber", "LastUpdated"]).any():
        raise ValueError("Konflik observasi pada ID dan waktu yang sama")
    data = data.loc[data.Capacity.gt(0) & data.Occupancy.between(0, data.Capacity)].copy()
    if data.groupby("SystemCodeNumber").Capacity.nunique().gt(1).any():
        raise ValueError("Perubahan kapasitas membutuhkan peninjauan protokol")
    return data.rename(columns=dict(zip(COLUMNS, ["parking_id", "capacity", "occupancy", "observed_at"])))


def build_grid(data):
    data = data.assign(date=data.observed_at.dt.normalize())
    first_point = pd.Timedelta(8 * 60 + 5, unit="min")
    offsets = pd.DataFrame({"offset": pd.timedelta_range(first_point, periods=18, freq=STEP)})
    grid = data[["parking_id", "date"]].drop_duplicates().merge(offsets, how="cross")
    grid["issue_time"] = grid.date + grid.pop("offset")
    aligned = pd.merge_asof(
        grid.sort_values("issue_time"), data.sort_values("observed_at"),
        left_on="issue_time", right_on="observed_at", by=["parking_id", "date"],
        direction="backward", tolerance=TOLERANCE,
    )
    return aligned.sort_values(["parking_id", "issue_time"]).reset_index(drop=True)
