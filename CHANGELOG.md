# NetSentry — Changelog (append-only, §26)

## 2026-12-04 — T-000 — Bootstrap repository and control files
Session: arena-session-1. Changes: repo layout §4.2, AGENTS.md (§28-29 verbatim), TASKS.md (§31 ledger), STATUS.md, CHANGELOG.md, config/{settings,thresholds,schema_versions}.yaml, requirements.txt, .gitignore, scripts/check_state.py. Verification: `python scripts/check_state.py` exit 0 (see STATUS.md). Remaining: T-001..T-024.

## 2026-12-04 — T-001 — Networking fundamentals notes
Session: arena-session-1. Changes: docs/NETWORKING_FUNDAMENTALS.md (packet-to-flow, OSI/TCP-IP, Wireshark authorised-traffic procedure). Verification: file present, reviewed against §5. Remaining: T-002.

## 2026-12-04 — T-002 — Acquire and document UNSW-NB15
Session: arena-session-1. Changes: docs/DATASET_DICTIONARY.md, scripts/download_dataset.py (provenance + SHA-256). Real CSVs not downloadable in sandbox (host allowlist); synthetic-demo fallback implemented and explicitly labelled in src/data/synthetic.py + loader metadata. Verification: `python scripts/download_dataset.py` reports NOT PRESENT + official URL; synthetic SHA-256 recorded in training meta. Remaining: T-003.

## 2026-12-04 — T-003 — Dataset reconnaissance notebook
Session: arena-session-1. Changes: notebooks/01_dataset_reconnaissance.ipynb (10 outputs of §6.4 as executable cells). Verification: notebook JSON valid; equivalent code executed via tests. Remaining: T-004.

## 2026-12-04 — T-004 — Dataset loader and validator
Session: arena-session-1. Changes: src/data/{loader,validator,synthetic}.py. Verification: pytest tests/unit/test_data.py passed. Remaining: T-005.

## 2026-12-04 — T-005 — Leakage and duplicate investigation
Session: arena-session-1. Changes: docs/DATA_PREPROCESSING.md, notebooks/02_preprocessing_validation.ipynb, src/features/splits.duplicate_overlap. Verification: test_features duplicate test passed. Remaining: T-006.

## 2026-12-04 — T-006 — Preprocessing pipeline and splits
Session: arena-session-1. Changes: src/features/{schema,preprocessing,splits}.py, config/*.yaml. Verification: pytest tests/unit/test_features.py passed (unseen category, stratified split, persisted indices). Remaining: T-007.

## 2026-12-04 — T-007 — Evaluation module
Session: arena-session-1. Changes: src/models/evaluate.py (confusion, P/R/F1, ROC/PR-AUC, FPR, Brier, ECE, latency). Verification: pytest tests/unit/test_models.py passed on known inputs. Remaining: T-008.

## 2026-12-04 — T-008 — Baseline models
Session: arena-session-1. Changes: src/models/train.py (LR, DecisionTree), notebooks/03. Verification: training run via scripts/train.py produced reports/experiments/*.json with seeds/validation metrics. Remaining: T-009.

## 2026-12-04 — T-009 — Random Forest, XGBoost and binary model selection
Session: arena-session-1. Changes: train.py (RF, XGBoost), scripts/train.py selection-on-validation + single test evaluation, reports/experiments/model_comparison.{json,md}, models/*.joblib + *.json with SHA-256. Verification: scripts/train.py executed; test metrics in model_comparison.json (synthetic-demo labelled). Remaining: T-010.

## 2026-12-04 — T-010 — Multiclass models and uncertainty rule
Session: arena-session-1. Changes: multiclass training in train.py, per-class metrics/confusion in reports, uncertainty threshold in config/thresholds.yaml. Verification: model_comparison.json per_class present. Remaining: T-011.

## 2026-12-04 — T-011 — Anomaly detection
Session: arena-session-1. Changes: src/detection/anomaly.py (IsolationForest + LOF novelty=True, fit on normal only, threshold sweep). Verification: pytest tests/unit/test_detection.py anomaly test passed. Remaining: T-012.

## 2026-12-04 — T-012 — SHAP explainer
Session: arena-session-1. Changes: src/explainability/{shap_explainer,report_generator}.py (TreeExplainer, one-hot aggregation, unavailable path). Verification: pytest tests/unit/test_explainability.py passed. Remaining: T-013.

## 2026-12-04 — T-013 — Calibration and threat scoring
Session: arena-session-1. Changes: src/detection/{calibration,threat_scoring}.py, config/thresholds.yaml bands. Verification: test_detection threat/calibration tests passed; Brier/ECE via evaluate.calibration_error. Remaining: T-014.

## 2026-12-04 — T-014 — Decision engine
Session: arena-session-1. Changes: src/detection/decision_engine.py (decided/inconclusive/rejected, version traceability). Verification: test_detection decision tests passed. Remaining: T-015.

## 2026-12-04 — T-015 — Flow schema and parser
Session: arena-session-1. Changes: src/ingestion/{schema,flow_parser,flow_reader,capture}.py. Verification: pytest tests/unit/test_ingestion.py passed (deterministic flow_id, Zeek parse + quarantine). Remaining: T-016.

## 2026-12-04 — T-016 — PCAP/Zeek pipeline with adapter
Session: arena-session-1. Changes: docs/FLOW_MAPPING.md (reduced-schema strategy 2, Zeek runtime WSL2/Docker decision, known risks). Verification: ingestion tests + Zeek-to-DB integration test passed. Remaining: T-017.

## 2026-12-04 — T-017 — SQLite persistence layer
Session: arena-session-1. Changes: src/utils/db.py (FK, parameterised, schema_version, idempotent flow_id), src/alerts/manager.py. Verification: pytest tests/unit/test_db_alerts.py passed (dedup, lifecycle, restart via file DB). Remaining: T-018.

## 2026-12-04 — T-018 — FastAPI service
Session: arena-session-1. Changes: src/api/{main,routes,schemas,services}, docs/API_DOCUMENTATION.md. Verification: pytest tests/unit/test_api.py passed (health, predict, error format, alerts/statistics/models). Remaining: T-019.

## 2026-12-04 — T-019 — Integration tests
Session: arena-session-1. Changes: tests/integration/test_pipeline.py (dataset->DB, Zeek->DB). Verification: pytest tests/integration/ passed. Remaining: T-020.

## 2026-12-04 — T-020 — Streamlit dashboard
Session: arena-session-1. Changes: src/dashboard/app.py (6 pages: Overview, Live Monitoring, Threat Intelligence, Alert Management, Model Analytics, System Configuration; backend-only data, loading/error states). Verification: app imports; manual API-backed check via TestClient. Remaining: T-021.

## 2026-12-04 — T-021 — Alert management workflow
Session: arena-session-1. Changes: PATCH /alerts/{id} with lifecycle/outcome validation, dashboard Alert Management form. Verification: test_api + test_db_alerts update tests passed. Remaining: T-022.

## 2026-12-04 — T-022 — Security review
Session: arena-session-1. Changes: docs/SECURITY.md, tests/unit/test_security.py (hash fail-closed, log sanitisation), localhost bind + API-key + size limits in api/main.py. Verification: pytest tests/unit/test_security.py passed. Remaining: T-023.

## 2026-12-04 — T-023 — Documentation and deployment instructions
Session: arena-session-1. Changes: README.md (install/run/demo), docs/*.md (10 files per §18). Verification: clean-checkout steps in README; docs present. Remaining: T-024.

## 2026-12-04 — T-024 — End-to-end demonstration and acceptance check
Session: arena-session-1. Changes: reports/experiments/model_comparison.md, STATUS.md handoff with AC-01..AC-21 evidence table. Verification: full pytest suite + scripts/train.py + API TestClient (see STATUS.md latest verification). Remaining: human decisions in STATUS.md (real UNSW acquisition, Zeek runtime confirmation, severity-band validation).
