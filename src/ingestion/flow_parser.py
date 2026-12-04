"""Zeek conn.log parser + quarantine (§12.2). Never silently drop malformed records."""
from __future__ import annotations
import json
from .schema import FlowRecord, make_flow_id

def parse_zeek_conn_log(path: str, capture_id: str = "zeek-capture-001",
                        extractor_version: str = "zeek-conn.log-v1"):
    """Parse Zeek conn.log (JSON or TSV). Returns (flows, quarantined)."""
    flows, quarantined = [], []
    with open(path) as f:
        lines = f.readlines()
    for i, line in enumerate(lines):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            if line.startswith("{"):
                rec = json.loads(line)
            else:
                # TSV fallback: ts uid id.orig_h id.orig_p id.resp_h id.resp_p proto service duration ...
                parts = line.split("\t")
                if len(parts) < 13:
                    raise ValueError("too_few_fields")
                rec = {"ts": parts[0], "id.orig_h": parts[2], "id.orig_p": parts[3],
                       "id.resp_h": parts[4], "id.resp_p": parts[5], "proto": parts[6],
                       "service": parts[7], "duration": parts[8], "orig_bytes": parts[9],
                       "resp_bytes": parts[10], "conn_state": parts[11],
                       "orig_pkts": parts[12] if len(parts) > 12 else 0,
                       "resp_pkts": parts[13] if len(parts) > 13 else 0}
            ts = str(rec.get("ts", ""))
            src = str(rec.get("id.orig_h") or rec.get("orig_h") or "")
            dst = str(rec.get("id.resp_h") or rec.get("resp_h") or "")
            if not src or not dst:
                raise ValueError("missing_endpoints")
            flow_id = make_flow_id(capture_id, src, int(rec.get("id.orig_p", 0)),
                                   dst, int(rec.get("id.resp_p", 0)), str(rec.get("proto", "")), ts)
            flows.append(FlowRecord(
                flow_id=flow_id, capture_id=capture_id, extractor_version=extractor_version,
                timestamp=ts, source_ip=src, destination_ip=dst,
                source_port=int(rec.get("id.orig_p", 0)), destination_port=int(rec.get("id.resp_p", 0)),
                protocol=str(rec.get("proto", "")), duration=float(rec.get("duration", 0) or 0),
                forward_packets=int(rec.get("orig_pkts", 0) or 0), backward_packets=int(rec.get("resp_pkts", 0) or 0),
                forward_bytes=int(rec.get("orig_bytes", 0) or 0), backward_bytes=int(rec.get("resp_bytes", 0) or 0),
                connection_state=str(rec.get("conn_state", ""))))
        except Exception as e:
            quarantined.append({"line": i + 1, "raw": line[:500], "reason": str(e)})
    return flows, quarantined

def flow_to_unsw_reduced(flow: FlowRecord) -> dict:
    """Adapter: FlowRecord -> reduced UNSW schema dict (§12.4 strategy 2)."""
    return {"dur": flow.duration, "proto": flow.protocol, "service": flow.connection_state and "-" or "-",
            "state": flow.connection_state, "spkts": flow.forward_packets, "dpkts": flow.backward_packets,
            "sbytes": flow.forward_bytes, "dbytes": flow.backward_bytes}
