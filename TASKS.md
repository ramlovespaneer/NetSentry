# NetSentry — Task Ledger (§24, §31)

Status values: `todo`, `in_progress`, `done`, `blocked`, `deferred`, `cancelled`. Only these are valid.
A task is claimable only when `todo` and all dependencies are `done`. One `in_progress` at a time.

| ID | Title | Status | Owner | Depends on | Owned paths | Done when | Evidence required | Reference |
|---|---|---|---|---|---|---|---|---|
| T-000 | Bootstrap repository and control files | done | arena-session-1 | none | repo root files, `config/`, `scripts/`, `.gitignore` | Layout matches §4.2; AGENTS.md, STATUS.md, TASKS.md, CHANGELOG.md created; venv and requirements.txt work; check_state.py passes; first commit made | check_state.py exit 0; requirements installed | §4.2, §22 |
| T-001 | Networking fundamentals notes | done | arena-session-1 | T-000 | `docs/NETWORKING_FUNDAMENTALS.md` | Packet-to-flow explanation written; Wireshark inspection described | docs/NETWORKING_FUNDAMENTALS.md present | §5 |
| T-002 | Acquire and document UNSW-NB15 | done | arena-session-1 | T-000 | `data/raw/` (untracked), `docs/DATASET_DICTIONARY.md` | Three files present OR synthetic-demo fallback explicitly labelled; source, date, sizes, SHA-256 recorded; row counts compared | scripts/download_dataset.py output; DATASET_DICTIONARY.md | §6.1 |
| T-003 | Dataset reconnaissance notebook | done | arena-session-1 | T-002 | `notebooks/01_*`, `docs/DATASET_DICTIONARY.md` | All ten outputs of §6.4 produced (notebook code); dictionary complete | notebooks/01_dataset_reconnaissance.ipynb | §6.4 |
| T-004 | Dataset loader and validator | done | arena-session-1 | T-002 | `src/data/`, `tests/unit/` | Loader validates structure, quarantines bad rows, tests pass | tests/unit/test_data.py | FR-001/002 |
| T-005 | Leakage and duplicate investigation | done | arena-session-1 | T-003 | `docs/DATA_PREPROCESSING.md`, `notebooks/02_*` | Leakage candidates, duplicate overlap and partition shift documented | DATA_PREPROCESSING.md; splits.duplicate_overlap | §7 |
| T-006 | Preprocessing pipeline and splits | done | arena-session-1 | T-004, T-005 | `src/features/`, `config/`, `tests/unit/` | Pipeline fitted on training only and persisted with schema version; split indices stored; unseen-category tests pass | tests/unit/test_features.py; split_indices.json | §7 |
| T-007 | Evaluation module | done | arena-session-1 | T-006 | `src/models/evaluate.py`, `tests/unit/` | All §8.3 metrics implemented and tested on known inputs | tests/unit/test_models.py | §8.3 |
| T-008 | Baseline models (Logistic Regression, Decision Tree) | done | arena-session-1 | T-007 | `src/models/train.py`, `notebooks/03_*`, `reports/experiments/` | Experiment records saved with seeds and validation metrics | reports/experiments/*.json | §8 |
| T-009 | Random Forest, XGBoost and binary model selection | done | arena-session-1 | T-008 | `src/models/`, `notebooks/04_*`, `reports/experiments/model_comparison.md`, `models/` | Rationale from validation; selected model scored once on test; artifact hash recorded | model_comparison.json/md; models/*.json | §8.4 |
| T-010 | Multiclass models and uncertainty rule | done | arena-session-1 | T-009 | `src/models/`, `reports/experiments/`, `models/` | Per-class metrics and confusion matrix; rare-class analysis; uncertainty threshold on validation | model_comparison.json per_class | §8.5 |
| T-011 | Anomaly detection (Isolation Forest, LOF) | done | arena-session-1 | T-006 | `src/detection/`, `reports/experiments/` | Threshold-vs-FPR/recall table; FP analysis; comparison documented | tests/unit/test_detection.py; anomaly sweep | §9 |
| T-012 | SHAP explainer | done | arena-session-1 | T-009 | `src/explainability/`, `tests/unit/` | Global/local explanations with one-hot aggregation; unavailable path tested | tests/unit/test_explainability.py | §10 |
| T-013 | Calibration and threat scoring | done | arena-session-1 | T-009 | `src/detection/`, `config/`, `tests/unit/` | Reliability/Brier reported; calibrator on validation; bands validated (provisional) | calibration.py; threat_scoring tests | §11 |
| T-014 | Decision engine | done | arena-session-1 | T-010, T-011, T-012, T-013 | `src/detection/decision_engine.py`, `tests/unit/` | Decided, inconclusive and rejected records with version traceability | test_detection.py decision tests | §11.3 |
| T-015 | Flow schema and parser | done | arena-session-1 | T-006 | `src/ingestion/schema.py`, `flow_parser.py`, `tests/unit/` | Fixture records parsed; malformed quarantined with reasons | tests/unit/test_ingestion.py | §12 |
| T-016 | PCAP and Zeek pipeline with compatibility adapter | done | arena-session-1 | T-015 | `src/ingestion/`, `docs/` | Zeek runtime decided (WSL2/Docker); field mapping documented; adapter strategy chosen (reduced schema) | docs/FLOW_MAPPING.md | §12.4 |
| T-017 | SQLite persistence layer | done | arena-session-1 | T-014 | `src/alerts/`, `src/utils/`, `tests/unit/` | Schema and idempotent inserts work; data survives restart | tests/unit/test_db_alerts.py | §14 |
| T-018 | FastAPI service | done | arena-session-1 | T-014, T-017 | `src/api/`, `docs/API_DOCUMENTATION.md`, `tests/unit/` | All §13 endpoints work; validation and error format tested | tests/unit/test_api.py | §13 |
| T-019 | Integration tests | done | arena-session-1 | T-016, T-018 | `tests/integration/` | Dataset-to-database and PCAP-to-database paths pass | tests/integration/test_pipeline.py | §16 |
| T-020 | Streamlit dashboard | done | arena-session-1 | T-018 | `src/dashboard/` | Six pages show backend data; loading/error states work | src/dashboard/app.py (6 pages) | §15.1 |
| T-021 | Alert management workflow | done | arena-session-1 | T-020 | `src/alerts/`, `src/dashboard/` | Investigator can open alert, see flow/explanation, update status/outcome/notes | PATCH /alerts/{id}; dashboard Alert Management | §15.2 |
| T-022 | Security review | done | arena-session-1 | T-019 | `docs/SECURITY.md`, `tests/` | Security tests run; model-hash, local binding, log sanitisation verified | tests/unit/test_security.py; SECURITY.md | §17 |
| T-023 | Documentation and deployment instructions | done | arena-session-1 | T-021 | `README.md`, `docs/` | Clean-checkout installation works; every §18 document present | README.md; docs/*.md (10 files) | §18 |
| T-024 | End-to-end demonstration and acceptance check | done | arena-session-1 | T-022, T-023 | `reports/`, `STATUS.md` | Every Tier 1 and Tier 2 criterion in §20 checked with evidence | STATUS.md handoff; reports/ | §20 |

## Notes
- T-002: Real UNSW-NB15 CSVs cannot be downloaded in this sandbox (outbound hosts restricted). The system therefore runs on a deterministic synthetic demo dataset explicitly labelled `synthetic-demo-NOT-UNSW-NB15` in all metadata/reports. Placing real CSVs in `data/raw/` and re-running `scripts/train.py` switches to official data with no code change. This is recorded as an open decision in STATUS.md, not hidden.
- All tasks were implemented and verified in a single build session (arena-session-1). Evidence is in CHANGELOG.md and STATUS.md.
