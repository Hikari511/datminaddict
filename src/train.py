"""Jalankan select, lalu evaluate untuk keputusan validasi yang telah dibekukan."""
import argparse
import hashlib
from importlib.metadata import version
import json
import platform
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

from .evaluation import FAMILIES, HIGH_OCCUPANCY, detailed_metrics, metrics
from .features import FEATURES, prepare
from .forecast import predict_rate
from .preprocessing import OUT, SHA256

GRID = {"Persistence": [{}], "LinearRegression": [{}],
        "RandomForest": [{"n_estimators": 100, "max_depth": d} for d in (8, None)],
        "XGBoost": [{"n_estimators": n, "max_depth": d} for n in (100, 200) for d in (3, 5)]}
RULE = ["mae_slots", "rmse_slots", "family_order", "grid_order"]
SEED = 42
JOBS = 2
PACKAGES = ["pandas", "numpy", "scikit-learn", "xgboost", "joblib", "matplotlib", "seaborn", "streamlit", "pytest"]


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def fit_model(family, params, rows):
    if family == "Persistence":
        return None
    if family == "LinearRegression":
        estimator = LinearRegression()
    elif family == "RandomForest":
        estimator = RandomForestRegressor(**params, random_state=SEED, n_jobs=JOBS)
    elif family == "XGBoost":
        estimator = XGBRegressor(**params, objective="reg:squarederror", learning_rate=.05,
                                 random_state=SEED, n_jobs=JOBS)
    else:
        raise ValueError(f"Model tidak dikenal: {family}")
    encoding = ColumnTransformer([("id", OneHotEncoder(sparse_output=False), ["parking_id"]),
                                  ("numeric", StandardScaler(), FEATURES[1:])])
    model = Pipeline([("encoding", encoding), ("regressor", estimator)])
    return model.fit(rows[FEATURES], rows.target_rate)


def coverage(data):
    result = data.inputs.groupby("split").agg(inputs=("issue_time", "size"), ids=("parking_id", "nunique"))
    result["labelled"] = data.labelled.groupby("split").size()
    result["input_only"] = result.inputs - result.labelled
    result["days"] = data.labelled.groupby("split").issue_time.agg(lambda t: t.dt.normalize().nunique())
    return result


def prediction_table(rows):
    cols = ["parking_id", "issue_time", "observed_at", "prev_observed_at", "target_time",
            "target_observed_at", "capacity", "target_occupancy", "target_rate", "actual_slots"]
    return rows[cols].copy()


def record_prediction(predictions, family, rates):
    predictions[family + "_rate"] = rates
    predictions[family + "_slots"] = predictions.capacity * (1 - rates)


def select(data, out):
    train = data.labelled.loc[data.labelled.split.eq("train")]
    val = data.labelled.loc[data.labelled.split.eq("validation")]
    predictions = prediction_table(val)
    trials, selected = [], {}
    for fi, family in enumerate(FAMILIES):
        candidates = []
        for gi, params in enumerate(GRID[family]):
            model = fit_model(family, params, train)
            rates = predict_rate(model, val)
            row = {"model": family, "params": json.dumps(params), "family_order": fi,
                   "grid_order": gi, **metrics(val, rates)}
            candidates.append((row, rates))
            trials.append(row)
        best, rates = min(candidates, key=lambda item: tuple(item[0][k] for k in RULE))
        selected[family] = json.loads(best["params"])
        record_prediction(predictions, family, rates)
    table = pd.DataFrame(trials)
    winners = table.sort_values(RULE).drop_duplicates("model")
    product = winners.iloc[0].model
    table.to_csv(out / "validation_grid.csv", index=False)
    winners.to_csv(out / "validation_metrics.csv", index=False)
    predictions.to_csv(out / "validation_predictions.csv", index=False)
    by_id, conditions = detailed_metrics(predictions)
    by_id.to_csv(out / "validation_metrics_by_id.csv", index=False)
    conditions.to_csv(out / "validation_occupancy_metrics.csv", index=False)
    decision = {"product": product, "configs": selected, "rule": RULE, "family_order": FAMILIES,
                "grid": GRID, "seed": SEED, "n_jobs": JOBS, "high_occupancy": HIGH_OCCUPANCY,
                "features": FEATURES, "eligible_ids": data.eligible, "dataset_sha256": SHA256,
                "validation_sha256": hashlib.sha256((out / "validation_metrics.csv").read_bytes()).hexdigest()}
    write_json(out / "selection.json", decision)
    print(winners.to_string(index=False))


def evaluate(data, out):
    decision = json.loads((out / "selection.json").read_text(encoding="utf-8"))
    if (decision["features"] != FEATURES or decision["eligible_ids"] != data.eligible or
        decision["dataset_sha256"] != SHA256 or decision["high_occupancy"] != HIGH_OCCUPANCY or
        decision["validation_sha256"] != hashlib.sha256((out / "validation_metrics.csv").read_bytes()).hexdigest()):
        raise ValueError("Keputusan validasi tidak cocok dengan konfigurasi atau data")
    development = data.labelled.loc[data.labelled.split.ne("test")]
    test = data.labelled.loc[data.labelled.split.eq("test")]
    product = decision["product"]
    predictions = prediction_table(test)
    scores, importance = [], []
    model_hash = None
    for family, params in decision["configs"].items():
        model = fit_model(family, params, development)
        rates = predict_rate(model, test)
        record_prediction(predictions, family, rates)
        scores.append({"model": family, **metrics(test, rates)})
        if family in ("RandomForest", "XGBoost"):
            names = model["encoding"].get_feature_names_out()
            importance.extend({"model": family, "feature": name, "importance": float(weight)}
                              for name, weight in zip(names, model["regressor"].feature_importances_))
        if family == product and model is not None:
            path = out / "model.joblib"
            joblib.dump(model, path, compress=3)
            model_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    by_id, conditions = detailed_metrics(predictions)
    by_id.to_csv(out / "test_metrics_by_id.csv", index=False)
    conditions.to_csv(out / "test_occupancy_metrics.csv", index=False)
    predictions.to_csv(out / "test_predictions.csv", index=False)
    pd.DataFrame(importance).to_csv(out / "feature_importance.csv", index=False)
    scores = pd.DataFrame(scores)
    scores.to_csv(out / "test_metrics.csv", index=False)
    data.inputs.loc[data.inputs.split.eq("test")].drop(columns="split").to_csv(out / "replay_inputs.csv", index=False)
    coverage(data).to_csv(out / "coverage.csv")
    meta = {**decision, "kind": "ml" if model_hash else "persistence", "model_sha256": model_hash,
            "python": platform.python_version(), "versions": {p: version(p) for p in PACKAGES},
            "target": "Last valid observation at t+30min, maximum age 15min",
            "split_target_time": {"train_before": "2016-11-25", "test_from": "2016-12-06"},
            "clip_rate": [0, 1], "calendar_reference": "issue_time",
            "xgboost_fixed": {"objective": "reg:squarederror", "learning_rate": .05},
            "validation_metrics": pd.read_csv(out / "validation_metrics.csv").to_dict("records"),
            "test_metrics": scores.to_dict("records")}
    write_json(out / "model_metadata.json", meta)
    print(scores.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["select", "evaluate"])
    parser.add_argument("--out", type=Path, default=OUT, help="Direktori artefak satu eksperimen")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    (select if args.stage == "select" else evaluate)(prepare(), args.out)
