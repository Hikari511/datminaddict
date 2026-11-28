"""Metrik regresi untuk sampel berpasangan pada satu split."""
import numpy as np
import pandas as pd

FAMILIES = ["Persistence", "LinearRegression", "RandomForest", "XGBoost"]
HIGH_OCCUPANCY = 0.85


def metrics(rows, rates):
    residual_rate = np.asarray(rates) - rows.target_rate.to_numpy()
    residual_slots = rows.capacity.to_numpy() * (1 - np.asarray(rates)) - rows.actual_slots.to_numpy()
    absolute = pd.Series(abs(residual_slots), index=rows.index)
    return {"samples": len(rows), "ids": rows.parking_id.nunique(),
            "mae_slots": absolute.mean(), "rmse_slots": np.sqrt(np.mean(residual_slots**2)),
            "mae_rate": np.mean(abs(residual_rate)), "rmse_rate": np.sqrt(np.mean(residual_rate**2)),
            "macro_mae_slots": absolute.groupby(rows.parking_id).mean().mean()}


def detailed_metrics(predictions):
    by_id, conditions = [], []
    for family in FAMILIES:
        column = family + "_rate"
        for key, group in predictions.groupby("parking_id"):
            by_id.append({"parking_id": key, "model": family, **metrics(group, group[column])})
        high = predictions.target_rate.ge(HIGH_OCCUPANCY)
        for label, group in [(">=0.85", predictions.loc[high]), ("<0.85", predictions.loc[~high])]:
            if len(group):
                conditions.append({"target_occupancy_rate": label, "model": family, **metrics(group, group[column])})
    return pd.DataFrame(by_id), pd.DataFrame(conditions)
