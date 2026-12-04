"""Flow reader: Zeek logs -> FlowRecords -> reduced-schema dicts for detection."""
from __future__ import annotations
from .flow_parser import parse_zeek_conn_log, flow_to_unsw_reduced

def read_flows(zeek_log_path: str, capture_id: str = "zeek-capture-001"):
    flows, quarantined = parse_zeek_conn_log(zeek_log_path, capture_id=capture_id)
    reduced = [flow_to_unsw_reduced(f) for f in flows]
    return flows, reduced, quarantined
