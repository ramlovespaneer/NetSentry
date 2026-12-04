"""Model training (§8): LR -> DecisionTree -> RandomForest -> XGBoost, binary + multiclass.

Experiment records are written to reports/experiments/ with seeds, versions,
validation metrics and artifact SHA-256 (§8.2). Test set is used only for
final candidates (§8.4) — this module trains on train/val only; evaluation
on the official test partition happens in scripts/train.py after selection.
"""
from __future__ import annotations
import hashlib, json, time
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from ..features.preprocessing import build_preprocessor, ensure_feature_columns
from ..features.schema import TARGET_BINARY, TARGET_MULTICLASS, FEATURE_SCHEMA_VERSION, PREPROCESSING_VERSION
from ..utils.config import ROOT, get_setting
from ..utils.hashing import sha256_file
from .evaluate import binary_metrics, multiclass_metrics

def _make_model(name: str, seed: int):
    if name == "logistic_regression":
        return LogisticRegression(max_iter=1000, class_weight="balanced", random_state=seed)
    if name == "decision_tree":
        return DecisionTreeClassifier(random_state=seed, class_weight="balanced")
    if name == "random_forest":
        return RandomForestClassifier(n_estimators=200, random_state=seed, class_weight="balanced", n_jobs=-1)
    if name == "xgboost":
        from xgboost import XGBClassifier
        return XGBClassifier(n_estimators=200, max_depth=6, learning_rate=0.1, subsample=0.9,
                             eval_metric="logloss", random_state=seed, n_jobs=-1)
    raise ValueError(f"Unknown model: {name}")

def _scaled(name: str) -> bool:
    return name in ("logistic_regression",)  # tree models do not need scaling (§7.2)

def train_candidate(name: str, X_train, y_train, X_val, y_val, seed: int = 42, task: str = "binary"):
    pre = build_preprocessor(scaled=_scaled(name))
    Xtr = pre.fit_transform(ensure_feature_columns(X_train))
    Xva = pre.transform(ensure_feature_columns(X_val))
    model = _make_model(name, seed)
    t0 = time.time()
    # XGBoost needs numeric labels for multiclass
    classes = None
    if task == "multiclass" and name == "xgboost":
        classes = sorted(pd.Series(y_train).unique())
        label_map = {c: i for i, c in enumerate(classes)}
        model.fit(Xtr, pd.Series(y_train).map(label_map))
        pred_idx = model.predict(Xva)
        pred = [classes[i] for i in pred_idx]
        proba = model.predict_proba(Xva)
    else:
        model.fit(Xtr, y_train)
        pred = model.predict(Xva)
        proba = model.predict_proba(Xva) if hasattr(model, "predict_proba") else None
    duration = round(time.time() - t0, 3)
    if task == "binary":
        score = proba[:, 1] if proba is not None and proba.shape[1] > 1 else None
        metrics = binary_metrics(y_val, pred, score)
    else:
        metrics = multiclass_metrics(y_val, pred, proba)
    return {"model_name": name, "preprocessor": pre, "model": model, "metrics": metrics,
            "duration_s": duration, "task": task, "classes": classes}

def save_artifact(candidate: dict, out_dir: str | Path, version: str = "netsentry-v1") -> dict:
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    fname = f"{candidate['task']}_{candidate['model_name']}_{version}.joblib"
    path = out / fname
    joblib.dump({"preprocessor": candidate["preprocessor"], "model": candidate["model"],
                 "model_name": candidate["model_name"], "task": candidate["task"],
                 "classes": candidate.get("classes"),
                 "feature_schema_version": FEATURE_SCHEMA_VERSION,
                 "preprocessing_version": PREPROCESSING_VERSION}, path)
    digest = sha256_file(path)
    meta = {"artifact": fname, "sha256": digest, "model_name": candidate["model_name"],
            "task": candidate["task"], "version": version,
            "feature_schema_version": FEATURE_SCHEMA_VERSION,
            "preprocessing_version": PREPROCESSING_VERSION,
            "validation_metrics": candidate["metrics"], "duration_s": candidate["duration_s"]}
    (out / f"{candidate['task']}_{candidate['model_name']}_{version}.json").write_text(json.dumps(meta, indent=2, default=str))
    return meta

def run_all_experiments(train_df, val_df, seed: int = 42, out_dir: str | Path | None = None):
    out_dir = Path(out_dir or (ROOT / "reports/experiments")); out_dir.mkdir(parents=True, exist_ok=True)
    models_dir = ROOT / str(get_setting("models.dir", "models"))
    results = []
    for task, target in [("binary", TARGET_BINARY), ("multiclass", TARGET_MULTICLASS)]:
        for name in ["logistic_regression", "decision_tree", "random_forest", "xgboost"]:
            try:
                cand = train_candidate(name, train_df, train_df[target], val_df, val_df[target], seed=seed, task=task)
                meta = save_artifact(cand, models_dir)
                record = {"objective": f"{task} {name}", "model": name, "task": task, "seed": seed,
                          "dataset_version": get_setting("models.dataset_version", "synthetic-demo-v1"),
                          "feature_schema_version": FEATURE_SCHEMA_VERSION,
                          "preprocessing_version": PREPROCESSING_VERSION,
                          "duration_s": cand["duration_s"], "validation_metrics": cand["metrics"],
                          "artifact": meta["artifact"], "sha256": meta["sha256"]}
                results.append(record)
                (out_dir / f"{task}_{name}.json").write_text(json.dumps(record, indent=2, default=str))
            except Exception as e:
                results.append({"objective": f"{task} {name}", "model": name, "task": task, "error": str(e)})
    (out_dir / "all_experiments.json").write_text(json.dumps(results, indent=2, default=str))
    return results
