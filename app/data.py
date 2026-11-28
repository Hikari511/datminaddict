"""Akses lokal. Hanya halaman evaluasi/analitik membuka tabel berlabel."""
import json

import pandas as pd
import streamlit as st

from src.forecast import load_product
from src.preprocessing import OUT, read_raw


@st.cache_data(show_spinner=False)
def csv(name):
    frame = pd.read_csv(OUT / name)
    for col in ("issue_time", "target_time", "observed_at", "prev_observed_at"):
        if col in frame:
            frame[col] = pd.to_datetime(frame[col])
    return frame


@st.cache_data(show_spinner=False)
def document(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def raw():
    return read_raw()


@st.cache_resource(show_spinner=False)
def product():
    return load_product()


@st.cache_data(show_spinner=False)
def replay():
    return csv("replay_inputs.csv")


@st.cache_data(show_spinner=False)
def analytics(split):
    from src.features import TEST_START, VALIDATION_START, attach_labels, build_inputs
    from src.preprocessing import build_grid, clean

    source = raw()
    start, stop = {
        "train": (source.LastUpdated.min().normalize(), VALIDATION_START),
        "validation": (VALIDATION_START, TEST_START),
        "test": (TEST_START, source.LastUpdated.max().normalize() + pd.Timedelta(1,unit="D")),
    }[split]
    ids = document("model_metadata.json")["eligible_ids"]
    source = source.loc[source.SystemCodeNumber.isin(ids) & source.LastUpdated.between(start, stop, inclusive="left")]
    grid = build_grid(clean(source))
    samples = attach_labels(build_inputs(grid), grid)
    return source, grid, samples, start.date(), (stop - pd.Timedelta(1,unit="D")).date()


def default_time(rows):
    if rows.empty:
        raise ValueError("Daftar waktu replay kosong.")
    return rows.groupby("issue_time", sort=True).parking_id.nunique().idxmax()
