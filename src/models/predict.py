"""Inference wrapper with artifact-integrity verification (FR-021, §17)."""
from __future__ import annotations
import json
from pathlib import Path
import joblib
import pandas as pd
from ..features.preprocessing import ensure_feature_columns
from ..utils.hashing import sha256_file
from ..utils.logging_utils import get_logger

log = get_logger(__name__)

def load_artifact(path: str | Path, expected_sha256: str | None = None):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Model artifact missing: {p} — fail closed (§3.2)")
    actual = sha256_file(p)
    if expected_sha256 and actual.lower() != expected_sha256.lower():
        raise ValueError(f"Model artifact SHA-256 mismatch for {p}: expected {expected_sha256}, got {actual}")
    if expected_sha256:
        log.info("Verified model artifact SHA-256 for %s", p.name)
    bundle = joblib.load(p)  # only project-produced artifacts are loaded (§17)
    return bundle

def predict_with_bundle(bundle: dict, df: pd.DataFrame):
    X = ensure_feature_columns(df)
    Xt = bundle["preprocessor"].transform(X)
    model = bundle["model"]
    pred = model.predict(Xt)
    # XGBoost multiclass was trained on numeric labels; decode via stored classes
    classes = bundle.get("classes")
    if classes is not None:
        pred = [classes[int(i)] for i in pred]
    proba = model.predict_proba(Xt) if hasattr(model, "predict_proba") else None
    return pred, proba, Xt

def find_artifact(models_dir: str | Path, task: str, model_name: str, version: str = "netsentry-v1"):
    p = Path(models_dir) / f"{task}_{model_name}_{version}.joblib"
    meta_path = Path(models_dir) / f"{task}_{model_name}_{version}.json"
    expected = None
    if meta_path.exists():
        expected = json.loads(meta_path.read_text()).get("sha256")
    return p, expected
