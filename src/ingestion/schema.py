"""Internal flow schema (§12.3) — application contract, not UNSW equivalence."""
from __future__ import annotations
import hashlib
from dataclasses import dataclass, asdict

@dataclass
class FlowRecord:
    flow_id: str
    capture_id: str
    extractor_version: str
    timestamp: str  # UTC ISO8601
    source_ip: str
    destination_ip: str
    source_port: int
    destination_port: int
    protocol: str
    duration: float
    forward_packets: int
    backward_packets: int
    forward_bytes: int
    backward_bytes: int
    connection_state: str

    def to_dict(self): return asdict(self)

def make_flow_id(capture_id: str, source_ip: str, source_port: int,
                 destination_ip: str, destination_port: int, protocol: str, timestamp: str) -> str:
    raw = f"{capture_id}|{source_ip}|{source_port}|{destination_ip}|{destination_port}|{protocol}|{timestamp}"
    return hashlib.sha256(raw.encode()).hexdigest()[:32]

# Zeek -> UNSW reduced-schema mapping (§12.4). Documented in docs/FLOW_MAPPING.md.
# Strategy chosen: Reduced schema (strategy 2) — retrain/evaluate on derivable subset.
# Never rename Zeek fields to UNSW names silently; this mapping is explicit.
ZEEK_TO_UNSW_REDUCED = {
    "duration": "dur", "proto": "proto", "service": "service",
    "conn_state": "state", "orig_pkts": "spkts", "resp_pkts": "dpkts",
    "orig_bytes": "sbytes", "resp_bytes": "dbytes",
    # orig_ip_bytes/resp_ip_bytes are IP-level; orig_bytes is payload — see FLOW_MAPPING risk note.
}
REDUCED_SCHEMA_FEATURES = ["dur", "proto", "service", "state", "spkts", "dpkts", "sbytes", "dbytes"]
