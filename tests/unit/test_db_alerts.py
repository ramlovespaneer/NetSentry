from src.utils.db import init_db, get_connection, insert_flow, insert_alert, list_alerts, update_alert, statistics
from src.alerts.manager import build_alert, VALID_STATUSES

def test_idempotent_flow_and_alert_lifecycle(tmp_path):
    db = tmp_path / "test.db"
    init_db(db)
    conn = get_connection(db)
    flow = {"flow_id": "FLOW-TEST-1", "timestamp": "2026-01-01T00:00:00Z", "protocol": "tcp",
            "source_ip": "10.0.0.1", "destination_ip": "10.0.0.2", "prediction": "1",
            "threat_score": 90.0, "model_id": "netsentry-v1", "schema_version": "unsw-nb15-v1", "raw": {}}
    assert insert_flow(conn, flow) == "inserted"
    assert insert_flow(conn, flow) == "already_stored"  # FR-022 dedup
    decision = {"severity": "Critical", "predicted_category": "DoS", "threat_score": 90.0, "explanation": "test"}
    alert = build_alert("FLOW-TEST-1", decision)
    assert insert_alert(conn, alert) == "inserted"
    assert insert_alert(conn, alert) == "already_stored"
    assert len(list_alerts(conn)) == 1
    updated = update_alert(conn, alert["alert_id"], review_status="under_investigation", outcome="true_positive")
    assert updated["review_status"] == "under_investigation"
    assert statistics(conn)["total_flows"] == 1
    conn.close()
