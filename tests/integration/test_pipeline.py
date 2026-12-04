"""Integration: dataset -> preprocessing -> prediction -> decision -> alert -> DB (§16)."""
from src.data.synthetic import generate_synthetic_unsw_like
from src.features.splits import split_train_val
from src.models.train import train_candidate
from src.models.predict import predict_with_bundle
from src.detection.decision_engine import decide
from src.utils.db import init_db, get_connection, insert_flow, insert_alert, list_alerts
from src.alerts.manager import build_alert
import tempfile
from pathlib import Path

def test_dataset_to_database():
    df = generate_synthetic_unsw_like(n=800, seed=7)
    tr, va = split_train_val(df, seed=7)
    cand = train_candidate("random_forest", tr, tr["label"], va, va["label"], seed=7, task="binary")
    assert cand["metrics"]["f1"] > 0.5  # synthetic signal should be learnable
    bundle = {"preprocessor": cand["preprocessor"], "model": cand["model"]}
    pred, proba, _ = predict_with_bundle(bundle, va.head(5))
    decision = decide(attack_proba=float(proba[0][1]), top_proba=float(proba.max(axis=1)[0]),
                      predicted_category="Attack" if proba[0][1] >= 0.5 else "Normal")
    assert decision["decision_status"] in ("decided", "inconclusive")
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "int.db"; init_db(db); conn = get_connection(db)
        flow = {"flow_id": "FLOW-INT-1", "timestamp": "2026-01-01T00:00:00Z", "protocol": "tcp",
                "source_ip": "10.0.0.1", "destination_ip": "10.0.0.2", "prediction": str(pred[0]),
                "threat_score": decision["threat_score"], "model_id": "netsentry-v1",
                "schema_version": "unsw-nb15-v1", "raw": {}}
        assert insert_flow(conn, flow) == "inserted"
        if decision["alert_recommended"]:
            insert_alert(conn, build_alert("FLOW-INT-1", decision))
        conn.close()

def test_zeek_to_database():
    import json
    from src.ingestion.flow_parser import parse_zeek_conn_log
    rec = {"ts": "2026-01-01T00:00:00Z", "id.orig_h": "10.0.0.1", "id.orig_p": 1234,
           "id.resp_h": "10.0.0.2", "id.resp_p": 80, "proto": "tcp", "service": "http",
           "duration": 1.0, "orig_bytes": 100, "resp_bytes": 100, "conn_state": "SF",
           "orig_pkts": 2, "resp_pkts": 2}
    with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False) as f:
        f.write(json.dumps(rec) + "\n"); path = f.name
    flows, quarantined = parse_zeek_conn_log(path)
    assert len(flows) == 1 and not quarantined
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "zeek.db"; init_db(db); conn = get_connection(db)
        flow = {"flow_id": flows[0].flow_id, "timestamp": flows[0].timestamp, "protocol": flows[0].protocol,
                "source_ip": flows[0].source_ip, "destination_ip": flows[0].destination_ip,
                "prediction": "0", "threat_score": 10.0, "model_id": "netsentry-v1",
                "schema_version": "unsw-nb15-v1", "raw": flows[0].to_dict()}
        assert insert_flow(conn, flow) == "inserted"
        conn.close()
