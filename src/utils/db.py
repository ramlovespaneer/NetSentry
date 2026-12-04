"""SQLite persistence (§14): foreign keys, parameterised queries, schema-version table, idempotency."""
from __future__ import annotations
import sqlite3, json
from pathlib import Path
from ..utils.config import db_path

SCHEMA_VERSION = 1

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY, applied_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS models (
  model_id TEXT PRIMARY KEY, version TEXT, trained_time TEXT, dataset_version TEXT,
  feature_schema_version TEXT, preprocessing_version TEXT, artifact_sha256 TEXT, evaluation_report TEXT);
CREATE TABLE IF NOT EXISTS captures (
  capture_id TEXT PRIMARY KEY, source TEXT, captured_time TEXT, extraction_version TEXT,
  environment TEXT, experimental_label TEXT);
CREATE TABLE IF NOT EXISTS flows (
  flow_id TEXT PRIMARY KEY, timestamp TEXT, protocol TEXT, source_ip TEXT, destination_ip TEXT,
  prediction TEXT, threat_score REAL, model_id TEXT, schema_version TEXT, raw_json TEXT);
CREATE TABLE IF NOT EXISTS alerts (
  alert_id TEXT PRIMARY KEY, flow_id TEXT NOT NULL REFERENCES flows(flow_id),
  severity TEXT, category TEXT, threat_score REAL, explanation TEXT, created_time TEXT,
  review_status TEXT DEFAULT 'new', outcome TEXT, investigator_notes TEXT, model_id TEXT);
"""

def get_connection(path: str | Path | None = None) -> sqlite3.Connection:
    p = Path(path) if path else db_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(p))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db(path: str | Path | None = None) -> None:
    conn = get_connection(path)
    try:
        conn.executescript(SCHEMA_SQL)
        conn.execute("INSERT OR IGNORE INTO schema_version(version) VALUES (?)", (SCHEMA_VERSION,))
        conn.commit()
    finally:
        conn.close()

def insert_flow(conn, flow: dict) -> str:
    """Idempotent by flow_id (FR-022): returns 'inserted' or 'already_stored'."""
    cur = conn.execute("SELECT flow_id FROM flows WHERE flow_id=?", (flow["flow_id"],))
    if cur.fetchone():
        return "already_stored"
    conn.execute("""INSERT INTO flows(flow_id,timestamp,protocol,source_ip,destination_ip,prediction,threat_score,model_id,schema_version,raw_json)
                    VALUES (?,?,?,?,?,?,?,?,?,?)""",
                 (flow["flow_id"], flow.get("timestamp"), flow.get("protocol"), flow.get("source_ip"),
                  flow.get("destination_ip"), flow.get("prediction"), flow.get("threat_score"),
                  flow.get("model_id"), flow.get("schema_version"), json.dumps(flow.get("raw", {}))))
    conn.commit()
    return "inserted"

def insert_alert(conn, alert: dict) -> str:
    cur = conn.execute("SELECT alert_id FROM alerts WHERE alert_id=?", (alert["alert_id"],))
    if cur.fetchone():
        return "already_stored"
    conn.execute("""INSERT INTO alerts(alert_id,flow_id,severity,category,threat_score,explanation,created_time,review_status,outcome,investigator_notes,model_id)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                 (alert["alert_id"], alert["flow_id"], alert.get("severity"), alert.get("category"),
                  alert.get("threat_score"), alert.get("explanation"), alert.get("created_time"),
                  alert.get("review_status", "new"), alert.get("outcome"), alert.get("investigator_notes"),
                  alert.get("model_id")))
    conn.commit()
    return "inserted"

def list_alerts(conn, limit: int = 100):
    return [dict(r) for r in conn.execute("SELECT * FROM alerts ORDER BY created_time DESC LIMIT ?", (limit,))]

def get_alert(conn, alert_id: str):
    r = conn.execute("SELECT * FROM alerts WHERE alert_id=?", (alert_id,)).fetchone()
    return dict(r) if r else None

def update_alert(conn, alert_id: str, review_status=None, outcome=None, investigator_notes=None):
    if not get_alert(conn, alert_id):
        return None
    conn.execute("""UPDATE alerts SET review_status=COALESCE(?,review_status),
                    outcome=COALESCE(?,outcome), investigator_notes=COALESCE(?,investigator_notes)
                    WHERE alert_id=?""", (review_status, outcome, investigator_notes, alert_id))
    conn.commit()
    return get_alert(conn, alert_id)

def statistics(conn) -> dict:
    total_flows = conn.execute("SELECT COUNT(*) c FROM flows").fetchone()["c"]
    total_alerts = conn.execute("SELECT COUNT(*) c FROM alerts").fetchone()["c"]
    by_severity = {r["severity"]: r["c"] for r in conn.execute("SELECT severity, COUNT(*) c FROM alerts GROUP BY severity")}
    by_status = {r["review_status"]: r["c"] for r in conn.execute("SELECT review_status, COUNT(*) c FROM alerts GROUP BY review_status")}
    by_category = {r["category"]: r["c"] for r in conn.execute("SELECT category, COUNT(*) c FROM alerts GROUP BY category")}
    return {"total_flows": total_flows, "total_alerts": total_alerts,
            "alerts_by_severity": by_severity, "alerts_by_status": by_status, "alerts_by_category": by_category}
