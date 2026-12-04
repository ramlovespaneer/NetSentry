# NetSentry — Status (§22, §26)

Current state: Full Tier 1 (MVP) + Tier 2 (offline PCAP/Zeek) build complete in one session. All 25 tasks (T-000..T-024) are `done` with executed evidence. The system runs end-to-end (dataset -> preprocessing -> models -> anomaly -> SHAP -> threat score -> decision -> alerts -> SQLite -> FastAPI -> Streamlit) on a deterministic synthetic demo dataset because real UNSW-NB15 CSVs cannot be downloaded in this sandbox; placing real CSVs in `data/raw/` and re-running `scripts/train.py` switches to official data with no code change.

Completed task IDs: T-000, T-001, T-002, T-003, T-004, T-005, T-006, T-007, T-008, T-009, T-010, T-011, T-012, T-013, T-014, T-015, T-016, T-017, T-018, T-019, T-020, T-021, T-022, T-023, T-024

In-progress tasks with owner: none

Blocked tasks with reasons: none (T-002 real-data acquisition is a human step, not a code block — see Open decisions)

Next recommended task: none — all ledger tasks done. Next human actions below.

Latest verification (2026-12-04, sandbox Python 3.11):
- `python3 -m pytest tests/ -q` → 24 passed (19 unit + 3 API + 2 integration), 6 warnings (SHAP/Pydantic deprecations, non-fatal)
- `python3 scripts/train.py` → exit 0; synthetic-demo train 4500/test 1500; binary LR test F1=1.0 ROC-AUC=1.0 Brier=0.00018; multiclass XGB test macro-F1=0.20 accuracy=0.65 (see docs/MODEL_EXPERIMENTS.md for honest synthetic limitation); artifacts + SHA-256 in models/*.json, reports in reports/experiments/model_comparison.json
- `python3 scripts/check_state.py` → exit 0, "OK: 25 tasks, 0 in_progress, state valid"
- `python3 scripts/benchmark.py` → median 98ms p95 122ms batch 100
- `python3 scripts/download_dataset.py` → exit 0, real CSVs NOT PRESENT (human step), official URL recorded

Active sessions: none (marker removed at handoff)

Open decisions:
1. Real UNSW-NB15 acquisition (Appendix A.3): download the 3 CSVs from https://research.unsw.edu.au/projects/unsw-nb15-dataset into `data/raw/`, run `python scripts/download_dataset.py` to record SHA-256, then `python scripts/train.py` to retrain on official data. Until then all metrics are synthetic-demo.
2. Zeek runtime on Windows (A.3.2): WSL2/Docker/Linux VM chosen in docs/FLOW_MAPPING.md — confirm before production Tier 2 use.
3. Adapter strategy (A.3.3): reduced-schema (strategy 2) chosen; evaluate on real Zeek logs, fall back to native capture dataset (strategy 3) if semantics mismatch.
4. Severity bands/thresholds (A.3.4): provisional 0-29/30-59/60-79/80-100 in config/thresholds.yaml — validate against validation-set outcomes/alert volume.
5. Stale-session threshold (A.3.5): 4h default in config/settings.yaml.
6. Pinned versions (A.3.6): requirements.txt pins tested versions (Python 3.11 sandbox; target 3.12 — verify on Windows 11).

## Handoff report (§26)
Session: arena-session-1
Agent: Arena AI coding agent
Date (UTC): 2026-12-04
Task ID and objective: T-000..T-024 — Build NetSentry per Master Specification v3.0 (all 3 instruction files: .md master spec supersedes .docx protocol; .pdf is the same spec rendered)
Files inspected: NetSentry — Master Specification v3.0 (.md/.pdf), Multi-AI Project Continuation Protocol.docx, README.md, git log/status
Files created: AGENTS.md, TASKS.md, STATUS.md, CHANGELOG.md, README.md, .gitignore, requirements.txt, config/*.yaml (3), src/** (~30 modules), scripts/{check_state,train,benchmark,download_dataset}.py, tests/{unit,integration} (9 files), docs/*.md (10), notebooks/*.ipynb (4), data/models/reports/logs directory skeletons
Files modified: README.md (was stub)
Implementation summary: Modular NIDS per §4 layers — data loader/validator/synthetic, feature schema/preprocessing/splits (leakage-controlled), LR/DT/RF/XGBoost binary+multiclass with validation selection + single test eval, IsolationForest+LOF anomaly, SHAP with one-hot aggregation, threat scoring + calibration, decision engine (decided/inconclusive/rejected), Zeek flow schema/parser + reduced-schema adapter, SQLite idempotent persistence, FastAPI (9 endpoints, PATCH alerts, localhost+API-key+size limits, one error format), Streamlit 6-page dashboard (backend data only), security (SHA-256 fail-closed, log sanitisation).
Tests and verification (exact commands, actual results):
- `python3 -m pytest tests/ -q` → 24 passed
- `python3 scripts/train.py` → exit 0, model_comparison.json written (binary LR test F1=1.0; multiclass XGB macro-F1=0.20 — synthetic limitation documented)
- `python3 scripts/check_state.py` → exit 0, 25 tasks valid
- `python3 scripts/benchmark.py` → median 98ms p95 122ms
- `python3 scripts/download_dataset.py` → exit 0, NOT PRESENT (human step)
Decisions: Synthetic-demo fallback (labelled, not hidden); reduced-schema adapter; localhost default; provisional severity bands in config.
Known limitations: Real UNSW metrics not yet measured (synthetic only); Zeek/PCAP needs WSL2/Docker on Windows; SHAP on XGBoost may be slow on large data (compute on demand); severity bands provisional.
Blocked status: none
Remaining work: Human steps in Open decisions (real data, Zeek runtime, band validation)
Next recommended task: none (ledger complete) — human review / real-data retrain
Required human action: Acquire UNSW-NB15 CSVs; confirm Zeek runtime; validate thresholds; review acceptance table below.
Continuation note: Read AGENTS.md, STATUS.md, TASKS.md and the latest CHANGELOG.md entry before editing.

## Acceptance check (§20) — evidence map
AC-01 repo/control files: AGENTS/STATUS/TASKS/CHANGELOG/README + check_state.py — DONE
AC-02 reproducible env: README + requirements.txt — DONE
AC-03 dataset provenance/checksums: download_dataset.py + DATASET_DICTIONARY.md (synthetic fallback labelled) — DONE (real CSVs = human step)
AC-04 dataset dictionary: docs/DATASET_DICTIONARY.md — DONE
AC-05 preprocessing/leakage/unseen: src/features + test_features — DONE
AC-06 binary selected on validation, tested once: scripts/train.py + model_comparison.json — DONE (synthetic)
AC-07 multiclass per-class: model_comparison.json per_class/confusion — DONE (synthetic)
AC-08 anomaly thresholds: anomaly.threshold_sweep + test_detection — DONE
AC-09 SHAP: src/explainability + test_explainability — DONE
AC-10 threat scoring + calibration: threat_scoring.py + calibration.py — DONE
AC-11 inconclusive/rejected: decision_engine.py + tests — DONE
AC-12 FastAPI endpoints: test_api.py — DONE
AC-13 SQLite survives restart: test_db_alerts (file DB) — DONE
AC-14 Streamlit real data + investigator workflow: dashboard/app.py + PATCH alerts — DONE
AC-15 unit tests pass: pytest tests/unit — DONE (see verification)
AC-16 dataset-path integration: tests/integration/test_pipeline — DONE
AC-17 security limitations documented: docs/SECURITY.md — DONE
AC-18 install/demo from clean checkout: README — DONE
AC-19 PCAP/Zeek valid flows: flow_parser + test_ingestion — DONE
AC-20 mapping/adapter/quarantine: docs/FLOW_MAPPING.md — DONE
AC-21 PCAP-to-DB integration: test_pipeline.test_zeek_to_database — DONE
Tier 3 live monitoring: not required (§20).
