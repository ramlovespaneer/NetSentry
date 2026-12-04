# Flow Mapping — Zeek -> Reduced Schema (§12.4, T-016)
Adapter strategy chosen: **Reduced schema (strategy 2)** — retrain/evaluate on UNSW features derivable from Zeek with documented semantics. Strategy 3 (native capture dataset) is the fallback if semantics prove incompatible.
| Zeek conn.log | UNSW reduced | Meaning | Unit | Direction | Aggregation | Missing behaviour |
|---|---|---|---|---|---|---|
| duration | dur | connection duration | s | both | direct | 0 if absent -> quarantine if unparseable |
| proto | proto | transport protocol | - | - | direct | unknown -> one-hot ignore |
| service | service | detected service | - | - | direct (Zeek vocabulary differs; treat as categorical) | '-' unknown |
| conn_state | state | connection state | - | - | direct (vocabularies differ! SF vs FIN etc. — do not rename silently) | unknown category |
| orig_pkts | spkts | packets originator->responder | count | forward | direct | 0 |
| resp_pkts | dpkts | packets responder->originator | count | backward | direct | 0 |
| orig_bytes | sbytes | payload bytes forward (NOT orig_ip_bytes which is IP-level) | bytes | forward | direct | 0 |
| resp_bytes | dbytes | payload bytes backward | bytes | backward | direct | 0 |
Known risks: state/conn_state vocabularies differ; orig_bytes (payload) vs orig_ip_bytes (IP-level) — dataset byte definition must be confirmed; ct_* window features need aggregation stage (not in reduced schema, hence reduced model).
Zeek runtime on Windows: Zeek normally Linux/macOS — run in WSL2/Docker/Linux VM (§4.3). Scapy needs Npcap on Windows. Decision recorded here; verify current Zeek Windows support before Week 5 production use.
Malformed records are quarantined with reason (src/ingestion/flow_parser.py), never silently dropped.
