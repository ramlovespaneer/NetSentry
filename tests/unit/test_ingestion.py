import json, tempfile
from pathlib import Path
from src.ingestion.flow_parser import parse_zeek_conn_log, flow_to_unsw_reduced
from src.ingestion.schema import make_flow_id

def test_make_flow_id_deterministic():
    a = make_flow_id("c1", "1.1.1.1", 1234, "2.2.2.2", 80, "tcp", "2026-01-01")
    b = make_flow_id("c1", "1.1.1.1", 1234, "2.2.2.2", 80, "tcp", "2026-01-01")
    assert a == b and len(a) == 32

def test_parse_zeek_json_and_quarantine():
    rec = {"ts": "2026-01-01T00:00:00Z", "id.orig_h": "10.0.0.1", "id.orig_p": 1234,
           "id.resp_h": "10.0.0.2", "id.resp_p": 80, "proto": "tcp", "service": "http",
           "duration": 1.5, "orig_bytes": 500, "resp_bytes": 400, "conn_state": "SF",
           "orig_pkts": 5, "resp_pkts": 4}
    with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False) as f:
        f.write(json.dumps(rec) + "\n")
        f.write("not json at all\n")
        path = f.name
    flows, quarantined = parse_zeek_conn_log(path)
    assert len(flows) == 1 and flows[0].source_ip == "10.0.0.1"
    assert len(quarantined) == 1
    reduced = flow_to_unsw_reduced(flows[0])
    assert reduced["dur"] == 1.5 and reduced["sbytes"] == 500
