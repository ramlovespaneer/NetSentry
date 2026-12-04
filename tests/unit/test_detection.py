from src.detection.threat_scoring import threat_score_from_binary_proba, severity_from_score
from src.detection.decision_engine import decide
from src.detection.anomaly import AnomalyDetector, threshold_sweep
from src.data.synthetic import generate_synthetic_unsw_like

def test_threat_scoring():
    assert threat_score_from_binary_proba(0.9) == 90.0
    assert severity_from_score(90) == "Critical"
    assert severity_from_score(10) == "Low"
    assert severity_from_score(45) == "Moderate"
    assert severity_from_score(70) == "High"

def test_decision_decided_inconclusive_rejected():
    d = decide(attack_proba=0.95, top_proba=0.95, anomaly_score=0.9, predicted_category="DoS")
    assert d["decision_status"] == "decided" and d["alert_recommended"] is True
    inc = decide(attack_proba=0.5, top_proba=0.4)
    assert inc["decision_status"] == "inconclusive"
    rej = decide(schema_valid=False, rejection_reason="bad_schema")
    assert rej["decision_status"] == "rejected" and rej["threat_score"] is None

def test_anomaly_detector_and_sweep():
    df = generate_synthetic_unsw_like(n=400, seed=6)
    normal = df[df["label"] == 0]
    det = AnomalyDetector().fit(normal)
    scores = det.score(df.head(20))
    assert len(scores["anomaly_score"]) == 20
    rows = threshold_sweep(df.head(50)["label"].tolist(), det.score(df.head(50))["anomaly_score"])
    assert len(rows) == 6 and "false_positive_rate" in rows[0]
