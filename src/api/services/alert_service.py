"""Alert service: persists flows/alerts via SQLite (§14)."""
from __future__ import annotations
from ...utils.db import get_connection, init_db, insert_flow, insert_alert, list_alerts, get_alert, update_alert, statistics
from ...alerts.manager import build_alert

def persist_prediction(flow_dict: dict, decision: dict):
    init_db()
    conn = get_connection()
    try:
        flow = {"flow_id": decision["flow_id"], "timestamp": flow_dict.get("timestamp"),
                "protocol": flow_dict.get("protocol") or flow_dict.get("proto"),
                "source_ip": flow_dict.get("source_ip"), "destination_ip": flow_dict.get("destination_ip"),
                "prediction": decision.get("prediction"), "threat_score": decision.get("threat_score"),
                "model_id": decision.get("model_version"), "schema_version": decision.get("feature_schema_version"),
                "raw": flow_dict}
        dedup = insert_flow(conn, flow)
        alert_id = None
        if decision.get("alert_recommended"):
            alert = build_alert(decision["flow_id"], decision)
            insert_alert(conn, alert)
            alert_id = alert["alert_id"]
        return {"dedup": dedup, "alert_id": alert_id}
    finally:
        conn.close()

def get_alerts(limit: int = 100):
    init_db(); conn = get_connection()
    try: return list_alerts(conn, limit)
    finally: conn.close()

def get_alert_by_id(alert_id: str):
    init_db(); conn = get_connection()
    try: return get_alert(conn, alert_id)
    finally: conn.close()

def update_alert_by_id(alert_id: str, review_status=None, outcome=None, investigator_notes=None):
    init_db(); conn = get_connection()
    try: return update_alert(conn, alert_id, review_status, outcome, investigator_notes)
    finally: conn.close()

def get_statistics():
    init_db(); conn = get_connection()
    try: return statistics(conn)
    finally: conn.close()
