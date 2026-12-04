"""Decision engine (§11.3): decided / inconclusive / rejected, never silent."""
from __future__ import annotations
from ..utils.config import load_thresholds
from .threat_scoring import threat_score_from_binary_proba, severity_from_score

def decide(*, prediction=None, attack_proba=None, anomaly_score=None,
           predicted_category=None, top_proba=None, schema_valid=True,
           rejection_reason=None, explanation=None,
           model_version="netsentry-v1", feature_schema_version="unsw-nb15-v1",
           preprocessing_version="preproc-v1", thresholds=None) -> dict:
    thr = thresholds or load_thresholds()
    base = {"prediction": prediction, "attack_probability": attack_proba,
            "anomaly_score": anomaly_score, "predicted_category": predicted_category,
            "explanation": explanation or "explanation unavailable",
            "model_version": model_version, "feature_schema_version": feature_schema_version,
            "preprocessing_version": preprocessing_version}
    # Rejected: schema validation failure (§11.3)
    if not schema_valid:
        return {**base, "decision_status": "rejected",
                "rejection_reason": rejection_reason or "schema_validation_failed",
                "threat_score": None, "severity": None, "alert_recommended": False}
    # Inconclusive conditions
    min_top = thr.get("uncertainty", {}).get("min_top_probability", 0.60)
    reasons = []
    if attack_proba is None and top_proba is None:
        reasons.append("model_output_unreliable")
    if top_proba is not None and top_proba < min_top:
        reasons.append(f"top_probability_{top_proba:.2f}_below_{min_top}")
    disagree = thr.get("uncertainty", {}).get("disagreement_anomaly_score", 0.75)
    if anomaly_score is not None and attack_proba is not None:
        if (attack_proba < 0.3 and anomaly_score >= disagree) or (attack_proba > 0.8 and anomaly_score < 0.2):
            reasons.append("supervised_anomaly_disagreement")
    if reasons:
        score = threat_score_from_binary_proba(attack_proba) if attack_proba is not None else None
        return {**base, "decision_status": "inconclusive",
                "inconclusive_reason": ";".join(reasons),
                "threat_score": score,
                "severity": severity_from_score(score, thr) if score is not None else None,
                "alert_recommended": False}
    score = threat_score_from_binary_proba(attack_proba) if attack_proba is not None else 0.0
    severity = severity_from_score(score, thr)
    alert_cfg = thr.get("alert", {})
    alert = (score >= alert_cfg.get("min_threat_score_for_alert", 60)
             or severity == "Critical"
             or (anomaly_score is not None and anomaly_score >= alert_cfg.get("strong_anomaly_score", 0.75))
             or (predicted_category in alert_cfg.get("supported_attack_categories", [])))
    return {**base, "decision_status": "decided", "threat_score": score,
            "severity": severity, "alert_recommended": bool(alert)}
