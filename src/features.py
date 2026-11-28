"""Dua jalur memakai snapshot yang sama. Hanya jalur supervised membaca label."""
from dataclasses import dataclass

import pandas as pd

from .preprocessing import STEP, build_grid, clean, read_raw

FEATURES = ["parking_id", "capacity", "hour", "day_of_week", "is_weekend",
            "occupancy_rate", "lag_1_rate", "delta_rate"]
TIME_COLUMNS = ["issue_time", "observed_at", "prev_observed_at", "target_time"]
KEY = ["parking_id", "issue_time"]
VALIDATION_START = pd.Timestamp("2016-11-25")
TEST_START = pd.Timestamp("2016-12-06")


def build_inputs(grid):
    rows = grid.copy()
    group = rows.groupby(["parking_id", "date"], sort=False)
    rows["prev_observed_at"] = group.observed_at.shift()
    rows["lag_1_rate"] = group.occupancy.shift() / rows.capacity
    rows = rows.dropna(subset=["observed_at", "prev_observed_at"]).copy()
    rows = rows.loc[rows.issue_time.dt.time < pd.Timestamp("16:35").time()].copy()
    rows["target_time"] = rows.issue_time + STEP
    rows["occupancy_rate"] = rows.occupancy / rows.capacity
    rows["delta_rate"] = rows.occupancy_rate - rows.lag_1_rate
    rows["hour"] = rows.issue_time.dt.hour + rows.issue_time.dt.minute / 60
    rows["day_of_week"] = rows.issue_time.dt.dayofweek
    rows["is_weekend"] = rows.day_of_week.ge(5).astype(int)
    return rows[FEATURES + TIME_COLUMNS].sort_values(["issue_time", "parking_id"]).reset_index(drop=True)


def attach_labels(inputs, grid):
    labels = grid.dropna(subset=["observed_at"])[["parking_id", "issue_time", "observed_at", "occupancy"]]
    labels = labels.rename(columns={"issue_time": "target_time", "observed_at": "target_observed_at",
                                   "occupancy": "target_occupancy"})
    rows = inputs.merge(labels, on=["parking_id", "target_time"], validate="one_to_one")
    rows["target_rate"] = rows.target_occupancy / rows.capacity
    rows["actual_slots"] = rows.capacity - rows.target_occupancy
    return rows


def split_name(target_time):
    split = pd.Series("test", index=target_time.index)
    split.loc[target_time < TEST_START] = "validation"
    split.loc[target_time < VALIDATION_START] = "train"
    return split


def eligible_from_train(train):
    if not (train.target_time < VALIDATION_START).all():
        raise ValueError("Eligibility hanya menerima data train")
    counts = train.assign(date=train.target_time.dt.normalize()).groupby("parking_id").date.agg(["size", "nunique"])
    return sorted(counts.index[(counts["size"] >= 100) & (counts["nunique"] >= 10)])


@dataclass
class Dataset:
    raw: pd.DataFrame
    clean: pd.DataFrame
    grid: pd.DataFrame
    inputs: pd.DataFrame
    labelled: pd.DataFrame
    eligible: list


def prepare():
    raw = read_raw()
    data = clean(raw)
    grid = build_grid(data)
    inputs = build_inputs(grid)
    inputs["split"] = split_name(inputs.target_time)
    labelled = attach_labels(inputs, grid)
    eligible = eligible_from_train(labelled.loc[labelled.split.eq("train")])
    return Dataset(raw, data, grid, inputs.loc[inputs.parking_id.isin(eligible)].copy(),
                   labelled.loc[labelled.parking_id.isin(eligible)].copy(), eligible)
