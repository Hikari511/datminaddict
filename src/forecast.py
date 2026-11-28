"""Inferensi dari riwayat mentah dan ranking pada satu waktu prediksi."""
import json
import hashlib

import joblib
import numpy as np
import pandas as pd

from .features import FEATURES, build_inputs
from .preprocessing import OUT, build_grid, clean


def load_product(folder=OUT):
    meta = json.loads((folder / "model_metadata.json").read_text(encoding="utf-8"))
    if meta["features"] != FEATURES:
        raise ValueError("Kontrak fitur berbeda")
    model = None
    if meta["kind"] == "ml":
        path = folder / "model.joblib"
        if hashlib.sha256(path.read_bytes()).hexdigest() != meta["model_sha256"]:
            raise ValueError("Hash pipeline berbeda dari metadata")
        model = joblib.load(path)
    elif meta["kind"] != "persistence":
        raise ValueError("Jenis produk tidak dikenal")
    return meta, model


def predict_rate(model, rows):
    rate = rows.occupancy_rate.to_numpy() if model is None else model.predict(rows[FEATURES])
    return np.clip(np.asarray(rate, dtype=float), 0., 1.)


def rank(rows, rates):
    result = rows.copy()
    result["predicted_rate"] = rates
    result["free_ratio"] = 1 - rates
    result["free_slots"] = result.capacity * result.free_ratio
    return result.sort_values(["free_slots", "free_ratio", "parking_id"], ascending=[False, False, True]).reset_index(drop=True)


def forecast(raw, issue_time, parking_ids, product):
    meta, model = product
    t = pd.Timestamp(issue_time)
    ids = sorted(set(parking_ids))
    eligible = set(meta["eligible_ids"])
    if t.tz is not None or t != t.floor("min") or t.minute not in (5, 35) or not (515 <= t.hour*60+t.minute <= 965):
        raise ValueError("Gunakan titik grid waktu lokal 08:35–16:05")
    timestamps = pd.to_datetime(raw.LastUpdated)
    recent = raw.loc[raw.SystemCodeNumber.isin(eligible.intersection(ids)) &
                     timestamps.between(t.normalize(), t)]
    inputs = build_inputs(build_grid(clean(recent)))
    inputs = inputs.loc[inputs.issue_time.eq(t)].copy()
    missing = set(ids) - set(inputs.parking_id)
    status = [(k, "ID tidak didukung" if k not in eligible else "Observasi saat ini atau lag hilang/basi")
              for k in sorted(missing)]
    rates = predict_rate(model, inputs) if len(inputs) else np.array([], dtype=float)
    return rank(inputs, rates), pd.DataFrame(status, columns=["parking_id", "reason"])
