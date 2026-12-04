"""PCAP capture stub (§12, Tier 2/3). Passive only, no payload storage, authorised only."""
from __future__ import annotations
from pathlib import Path

def list_pcaps(directory: str | Path) -> list[Path]:
    d = Path(directory)
    if not d.exists():
        return []
    return sorted(list(d.glob("*.pcap")) + list(d.glob("*.pcapng")) + list(d.glob("*.cap")))

def pcap_to_flows(pcap_path: str | Path, capture_id: str = "pcap-001"):
    """Try Scapy if available; otherwise return empty + quarantine reason.

    Full Zeek processing is external (WSL2/Docker on Windows, §4.3/Appendix A.3).
    This stub keeps the interface testable without requiring Npcap/Zeek in CI.
    """
    p = Path(pcap_path)
    if not p.exists():
        return [], [{"reason": "pcap_not_found", "path": str(p)}]
    try:
        from scapy.all import rdpcap, IP, TCP, UDP  # type: ignore
        packets = rdpcap(str(p))
        # Minimal flow aggregation by 5-tuple (demonstration; Zeek is preferred in production)
        from collections import defaultdict
        agg = defaultdict(lambda: {"packets": 0, "bytes": 0, "ts": None})
        for pkt in packets:
            if IP in pkt:
                key = (pkt[IP].src, pkt[IP].dst, pkt[IP].proto)
                agg[key]["packets"] += 1; agg[key]["bytes"] += len(pkt)
                agg[key]["ts"] = float(pkt.time) if hasattr(pkt, "time") else None
        return [{"capture_id": capture_id, "key": str(k), **v} for k, v in agg.items()], []
    except ImportError:
        return [], [{"reason": "scapy_not_installed_or_no_capture_privilege", "path": str(p)}]
    except Exception as e:
        return [], [{"reason": str(e), "path": str(p)}]
