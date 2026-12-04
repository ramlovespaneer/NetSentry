"""Detection service: loads verified artifacts (or trains demo on demand), runs decision engine."""
from __future__ import annotations
import hashlib
from pathlib import Path
import pandas as pd
from ...utils.config import ROOT, get_setting, models_dir
from ...utils.logging_utils import get_logger
from ...models.predict import load_artifact, find_artifact, predict_with_bundle
from ...detection.decision_engine import decide
from ...detection.anomaly import AnomalyDetector
from ...explainability.shap_explainer import explain_prediction
from ...explainability.report_generator import render_explanation

log = get_logger(__name__)
_bundle = None
_anomaly = None

def _ensure_demo_model():
    """If no trained artifact exists, train a small synthetic demo model so clean-checkout demo works.

    This is explicitly a demo fallback; production must use scripts/train.py artifacts.
    """
    global _bundle
    if _bundle is not None:
        return _bundle
    md = models_dir()
    path, expected = find_artifact(md, "binary", "random_forest")
    if path.exists():
        _bundle = load_artifact(path, expected)
        return _bundle
    log.warning("No trained model found; training synthetic demo model on demand (not for production)")
    from ...data.loader import load_training_testing
    from ...features.splits import split_train_val
    from ...models.train import train_candidate
    train_df, test_df, meta = load_training_testing()
    tr, va = split_train_val(train_df, val_size=0.2, seed=42)
    cand = train_candidate("random_forest", tr, tr["label"], va, va["label"], seed=42, task="binary")
    from ...models.train import save_artifact
    save_artifact(cand, md)
    _bundle = {"preprocessor": cand["preprocessor"], "model": cand["model"],
               "model_name": "random_forest", "task": "binary",
               "feature_schema_version": "unsw-nb15-v1", "preprocessing_version": "preproc-v1"}
    return _bundle

def _ensure_anomaly():
    global _anomaly
    if _anomaly is not None:
        return _anomaly
    try:
        from ...data.loader import load_training_testing
        train_df, _, _ = load_training_testing()
        normal = train_df[train_df["label"] == 0]
        _anomaly = AnomalyDetector().fit(normal)
    except Exception as e:
        log.warning("Anomaly detector unavailable: %s", e)
        _anomaly = False
    return _anomaly

def predict_flow(flow_dict: dict) -> dict:
    bundle = _ensure_demo_model()
    df = pd.DataFrame([flow_dict])
    # Schema validation: at least one of dur/proto present (non-None) or reject (§13 never repair in API)
    if not flow_dict.get("dur") and not flow_dict.get("proto"):
        return decide(schema_valid=False, rejection_reason="missing_required_features")
    pred, proba, Xt = predict_with_bundle(bundle, df)
    p_attack = float(proba[0][1]) if proba is not None and proba.shape[1] > 1 else float(pred[0])
    top_proba = float(proba.max(axis=1)[0]) if proba is not None else None
    anomaly_score = None
    ad = _ensure_anomaly()
    if ad:
        try: anomaly_score = float(ad.score(df)["anomaly_score"][0])
        except Exception: pass
    expl = explain_prediction(bundle, df)
    explanation = render_explanation(str(pred[0]), p_attack, expl)
    decision = decide(prediction=str(pred[0]), attack_proba=p_attack, anomaly_score=anomaly_score,
                      top_proba=top_proba, explanation=explanation,
                      predicted_category="Attack" if p_attack >= 0.5 else "Normal")
    # Deterministic flow_id for idempotency (FR-022)
    flow_id = flow_dict.get("flow_id") or "FLOW-" + hashlib.sha256(
        pd.util.hash_pandas_object(df, index=True).values.tobytes()).hexdigest()[:16].upper()
    decision["flow_id"] = flow_id
    return decision

def model_status() -> dict:
    md = models_dir()
    artifacts = sorted([p.name for p in md.glob("*.joblib")])
    return {"model_version": "netsentry-v1", "artifacts": artifacts,
            "feature_schema_version": "unsw-nb15-v1", "preprocessing_version": "preproc-v1",
            "loaded": _bundle is not None}
