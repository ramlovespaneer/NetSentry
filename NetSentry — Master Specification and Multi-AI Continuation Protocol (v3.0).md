# NetSentry — Master Engineering Specification and Multi-AI Continuation Protocol

Version 3.0 · 5 December 2026 · Status: master document. Supersedes Master Engineering Specification v2.0 and the Multi-AI Project Continuation Protocol.

Project type: AI/ML, cybersecurity and network engineering · Target: Windows 11, Python 3.12, local application · GPU: not required · Tooling: VS Code with Codex or any AI coding agent · Initial duration: 6 weeks

## 0. How to use this document

This single file combines three things:

- **Part A (§1–20): the specification.** What NetSentry is, what it must do and how it must be built.
- **Part B (§21–30): the continuation protocol.** How several AI agents and humans work on one repository without repeating work, overwriting each other or losing context.
- **Part C (§31): the seed task ledger.** The six-week plan expressed as claimable tasks.

Appendix A lists every refinement made to the two source documents and the decisions that still need a human answer.

**Precedence when statements conflict:** (1) safety and security rules (§2.2, §17, §28); (2) Part A; (3) Part B procedures; (4) Part C. An agent that finds a conflict records it under *Open decisions* in STATUS.md and proposes the smallest correction. It never resolves the conflict silently.

**Bootstrap.** Task T-000 splits this file into repository files: AGENTS.md (§28–29 verbatim), TASKS.md (§24 format plus the §31 ledger), STATUS.md and CHANGELOG.md (§26 formats) and docs/. From then on those files hold the live project state. This document stays the source of truth for scope and design; changing it requires a version bump and a CHANGELOG entry.

# Part A — Specification

## 1. Summary

NetSentry is a machine-learning-assisted Network Intrusion Detection System (NIDS). It analyses network traffic, flags suspicious flows, classifies likely attack types, scores severity, explains its predictions and gives investigators an interface for monitoring and review. It starts as an offline, dataset-based system and grows into a local application that can process authorised captured traffic.

It is a modular engineering system with independently testable components, not a notebook that turns a CSV into predictions.

**Capabilities (delivered by tier, see §2.1):** traffic ingestion; flow extraction; feature engineering and validation; binary and multiclass classification; unsupervised anomaly detection; explainable predictions; threat scoring and severity; alert generation and persistence; API access; dashboard; model evaluation and version tracking; reproducible experiments.

**Disciplines involved:** networking, cybersecurity, data engineering, machine learning, explainable AI, backend (FastAPI), database (SQLite), frontend (Streamlit) and software engineering.

**Principles:** correctness before complexity; reproducibility before optimisation; measured results before feature expansion; modular architecture before coupling; explainability before opaque automation; passive detection before automated response; validated data before training; independent testing before integration. A feature is complete only when it is implemented, tested, verified, documented and integrated (§25).

## 2. Scope and delivery tiers

### 2.1 Delivery tiers

| Tier | Name | Content | In six-week plan |
| --- | --- | --- | --- |
| 1 | MVP: dataset pipeline | UNSW-NB15 → preprocessing → binary and multiclass models → anomaly detection → SHAP → threat score → decision engine → alerts → SQLite → FastAPI → Streamlit → tests. No capture required. | Yes (Weeks 1–4, 6) |
| 2 | Offline network ingestion | PCAP → Zeek or another extractor → flow records → schema adapter → detection pipeline | Yes (Week 5) |
| 3 | Authorised live monitoring | Live capture with documented authorisation, after Tier 2 is verified | No |
| R | Research extensions | §19 | No |

Version 2.0 called PCAP ingestion “advanced” but also scheduled it in Week 5 and required it in the final acceptance criteria. This version keeps it in the plan as Tier 2 and splits the acceptance criteria by tier (§20).

### 2.2 Explicit exclusions

NetSentry will not automatically block connections, modify packets, terminate sessions, run offensive security operations, intercept traffic without authorisation, describe a suspicious flow as a confirmed compromise, or retrain and deploy models without validation. It is a passive detection and investigation platform. Its outputs are investigative signals; it does not replace a SIEM, firewall, endpoint detection or an incident-response team.

## 3. Requirements

### 3.1 Functional requirements

| ID | Requirement | Priority | Tier |
| --- | --- | --- | --- |
| FR-001 | Load supported labelled datasets | Critical | 1 |
| FR-002 | Validate dataset structure | Critical | 1 |
| FR-003 | Generate dataset statistics | Critical | 1 |
| FR-004 | Preprocess numerical and categorical features | Critical | 1 |
| FR-005 | Prevent training and testing data leakage | Critical | 1 |
| FR-006 | Train binary classification models | Critical | 1 |
| FR-007 | Train multiclass classification models | Critical | 1 |
| FR-008 | Evaluate model performance | Critical | 1 |
| FR-009 | Generate anomaly scores | High | 1 |
| FR-010 | Generate SHAP explanations | High | 1 |
| FR-011 | Calculate threat scores | High | 1 |
| FR-012 | Generate structured alerts | High | 1 |
| FR-013 | Persist detection results | High | 1 |
| FR-014 | Expose prediction endpoints | High | 1 |
| FR-015 | Display monitoring information | High | 1 |
| FR-016 | Process PCAP-derived flow records | High | 2 |
| FR-017 | Support authorised live monitoring | Advanced | 3 |
| FR-018 | Maintain model version metadata | High | 1 |
| FR-019 | Track data and feature-schema versions | High | 1 |
| FR-020 | Support future RAG integration | Research | R |
| FR-021 | Verify model-artifact integrity (SHA-256) before loading | High | 1 |
| FR-022 | Deduplicate repeated observations deterministically | High | 1 |
| FR-023 | Let investigators update alert review status and notes | High | 1 |

FR-021 to FR-023 are new in version 3.0.

### 3.2 Non-functional requirements

**Performance.** Run on a conventional laptop without a GPU. Process data in batches, avoid holding several full copies of a dataset in memory, keep training separate from inference, and compute SHAP on demand or for alerting records rather than for every row. Measure inference latency (median and 95th percentile) with a benchmark script; set targets from measurements, never from assumptions.

**Reliability.** Reject or quarantine invalid records; never silently repair them. Fail with a clear error when a model file is missing. Check model, preprocessing and schema version compatibility at load time. Database failures must never silently discard alerts. Log application failures. Repeated observations must not create duplicate records (§14).

**Maintainability.** One responsibility per module, consistent naming, documented public interfaces, typed interfaces where practical, no circular dependencies, centralised configuration (`config/` and `src/utils/config.py`), and notebooks kept out of production code.

**Security.** See §17.

## 4. Architecture and repository

### 4.1 Layers

Data sources → ingestion → feature processing → detection → explainability → decision → persistence → API → dashboard. Layers communicate only through documented interfaces.

| Layer | Responsibility | Must not |
| --- | --- | --- |
| Ingestion | Load datasets and PCAP-derived records, parse flows, flag malformed records, attach source metadata, validate schema | Contain training logic |
| Feature processing | Identify feature types, impute, encode, scale, enforce feature order, validate compatibility, version the feature schema | Be fitted on validation or test data |
| Detection | Supervised classification and anomaly scoring, operating independently at first | Combine outputs before each is evaluated |
| Explainability | Global importance, local explanations, structured and readable output | Claim to prove the cause of malicious activity |
| Decision | Interpret outputs, threat score, severity, uncertainty, alert recommendation | Block traffic or manipulate packets |
| Application | FastAPI, SQLite, Streamlit, configuration, logging | Contain model-training code |

The `src/` packages map onto the layers: `data` and `ingestion` to ingestion; `features` to feature processing; `models` and `detection` to detection; `explainability`; `alerts` and `detection/decision_engine.py` to decision; `api` and `dashboard` to application; `utils` is shared.

### 4.2 Repository layout

```
NetSentry/
├── AGENTS.md  STATUS.md  TASKS.md  CHANGELOG.md  README.md
├── requirements.txt  (plus a lock file)  .gitignore
├── config/          settings, thresholds, schema versions
├── data/            raw/  interim/  processed/  external/
├── notebooks/       exploration only
├── src/             data/ features/ models/ detection/ explainability/
│                    ingestion/ alerts/ api/ dashboard/ utils/
├── models/          versioned artifacts and metadata
├── reports/         figures/  experiments/
├── tests/           unit/  integration/
├── scripts/         includes check_state.py (§22)
├── logs/
└── docs/
```

**Repository rules.** Raw datasets are never modified and are not committed; their provenance and checksums are recorded in the docs. Notebooks never become the application architecture. Saved models carry a version and a SHA-256 hash. Credentials and private captures are never committed. Generated files are kept apart from source. Every verified milestone is committed.

### 4.3 Environment and dependencies

Windows 11, Python 3.12, VS Code, Git and an isolated virtual environment. Add dependencies only when a task needs them: data and ML first (NumPy, Pandas, SciPy, scikit-learn, XGBoost, imbalanced-learn, joblib, Matplotlib, Seaborn, Plotly, pytest); SHAP in Week 4; FastAPI, Uvicorn, SQLite and Scapy (only if needed) in Week 5; Streamlit in Week 6. Wireshark and Zeek are external tools. Keep one primary manifest with pinned versions, record important version changes, and do not run unrestricted upgrades in the final environment.

**Windows notes.** Wireshark installs Npcap, which Scapy needs for capture on Windows. Zeek is normally run on Linux or macOS: verify its current Windows support in the Zeek documentation before Week 5, and otherwise run it in WSL2, Docker or a Linux VM.

## 5. Networking foundations

Before building ingestion, the developer must understand the OSI and TCP/IP models, IPv4 addressing and subnets, ports, TCP connection setup and teardown, UDP, DNS, HTTP and HTTPS, ICMP, packet headers, flows, connection state, and packet and byte counters.

A **packet** is one unit of communication. A **flow** summarises communication between two endpoints over an observed interval: addresses, ports, protocol, duration, packet and byte counts per direction, and connection state. NetSentry's detection logic works on flow-level features.

Use Wireshark on authorised traffic to find the active interface and inspect TCP, UDP, DNS, connection establishment, addresses, ports, protocol fields and timing. Record the findings in `docs/NETWORKING_FUNDAMENTALS.md`.

**Done when** the developer can explain how raw packets become flow records and why flow statistics help detect intrusions.

## 6. Dataset acquisition and analysis

### 6.1 Source and provenance

Primary dataset: UNSW-NB15 (https://research.unsw.edu.au/projects/unsw-nb15-dataset). It contains normal traffic and nine attack categories. Acquire `UNSW_NB15_training-set.csv`, `UNSW_NB15_testing-set.csv` and `UNSW-NB15_features.csv` into `data/raw/`. Record the download source, date, file sizes, release information and a SHA-256 checksum for each file.

| Partition | Reference rows |
| --- | --: |
| Training | 175,341 |
| Testing | 82,332 |
| Total | 257,673 |

These are reference values; verify the actual files. Also check how the two partitions differ in class proportions. They are not random halves of one sample, so the test score is a harder generalisation check than a random split and must be reported with that limitation.

### 6.2 Targets

Binary target `label` (0 normal, 1 attack). Multiclass target `attack_cat` (expected: Normal plus nine attack types). Inspect the actual values, spelling and whitespace variants, and missing-value patterns before training. A missing category is never assumed to be normal traffic.

### 6.3 Feature analysis

Investigate numerical and categorical features, missing values, duplicates, distributions, correlations, class balance, identifier fields and possible target leakage. Important features include `dur`, `proto`, `service`, `state`, `spkts`, `dpkts`, `sbytes`, `dbytes`, `sttl`, `dttl`, `sload`, `dload`, `sinpkt` and `dinpkt`. Confirm every definition against the official feature file.

### 6.4 Reconnaissance notebook

`notebooks/01_dataset_reconnaissance.ipynb` must output: dimensions, feature list, data types, missing-value report, duplicate report, numerical statistics, categorical distributions, binary class distribution, attack-category distribution and an initial leakage investigation.

**Done when** a dataset dictionary exists (`docs/DATASET_DICTIONARY.md`) and the developer can justify including or excluding every model feature.

## 7. Data preprocessing and feature engineering

### 7.1 Learning problems

Binary: network-flow features → `label` → Normal or Attack. Multiclass: network-flow features → `attack_cat` → Normal or an attack category. Each task has its own target preparation and evaluation logic. For both, exclude `label`, `attack_cat` and `id` from the inputs, then investigate other fields for indirect leakage.

### 7.2 Pipeline

- **Missing values:** median imputation for numerical features; most-frequent imputation or an explicit unknown category for categorical features. Justify the choice from the data. Never replace missing values with zero by default.
- **Encoding:** one-hot encoding of `proto`, `service` and `state` with explicit unknown handling. Consider grouping rare categories (`min_frequency` / infrequent categories) so unseen values at inference degrade gracefully.
- **Scaling:** standardise for scale-sensitive algorithms (logistic regression, LOF); tree-based models and Isolation Forest do not need it. Keep algorithm-specific pipelines where necessary.
- **Implementation:** `SimpleImputer`, `OneHotEncoder`, `StandardScaler`, `ColumnTransformer` and `Pipeline`. The pipeline is fitted on training data only; the same fitted object is used for validation, testing and inference, and it is saved with the model together with its feature order and schema version.

### 7.3 Split strategy

1. Keep the official testing partition untouched.
2. Split the official training partition into training and validation sets with a fixed seed, stratified (on `attack_cat` for the multiclass task), after checking that rare classes are represented. Persist the split indices.
3. Use validation data for model selection, calibration and threshold tuning.
4. Evaluate only the selected model on the official test partition.
5. Quantify duplicate overlap between training, validation and test using row hashes.

The test partition must never influence preprocessing, model selection, calibration or thresholds.

### 7.4 Imbalanced data

Evaluate class distribution, per-class recall, macro and weighted F1 and the confusion matrix. Try class weights first, then resampling. SMOTE may be tested only inside the training pipeline, using imbalanced-learn's own `Pipeline` (scikit-learn's cannot resample). SMOTE on one-hot columns creates fractional category values, so prefer SMOTENC or another valid representation, and document the choice.

**Done when** the pipeline is reproducible, rejects incompatible inputs, preserves feature order, handles unseen categories, avoids leakage and is saved with the model.

## 8. Supervised machine learning

### 8.1 Model sequence

| Order | Model | Purpose |
| --- | --- | --- |
| 1 | Logistic Regression | Baseline; linear decision boundary |
| 2 | Decision Tree | Nonlinear rules; shows overfitting |
| 3 | Random Forest | Strong tree baseline; lower variance; SHAP support |
| 4 | XGBoost | Gradient boosting; compare generalisation and cost |

### 8.2 Experiment record

For every run record: objective, model, hyperparameters, dataset version, feature-schema version, preprocessing version, seed, training duration, validation metrics, test metrics (final candidates only), artifact version and SHA-256. Store a machine-readable record under `reports/experiments/` and summarise it in `docs/MODEL_EXPERIMENTS.md`.

### 8.3 Metrics

Confusion matrix (TP, TN, FP, FN); accuracy; precision = TP/(TP+FP); recall = TP/(TP+FN); F1 (harmonic mean of precision and recall); macro and weighted F1; per-class precision and recall; ROC-AUC and PR-AUC (one-vs-rest for multiclass); false-positive rate; calibration (§11); inference latency.

### 8.4 Model selection

Do not select on accuracy alone. Weigh recall on important attack categories, false-positive burden, macro F1, the gap between validation and test, calibration, latency, complexity and explainability. Write the selection rationale from validation results before looking at test results; the test results then confirm or challenge it.

### 8.5 Multiclass classification

Classes: Normal, Analysis, Backdoor, DoS, Exploits, Fuzzers, Generic, Reconnaissance, Shellcode, Worms. Procedure: inspect the category values; verify consistency with the binary label; prepare the target; reuse the validated preprocessing; train candidates; report per-class metrics and a confusion matrix; investigate errors on the rarest classes (verify counts; Worms and Shellcode are typically smallest); test imbalance treatments; document results.

The model must return a supported category, class probabilities where available, and an explicit uncertainty state when the prediction cannot be trusted (for example, top probability below a threshold set on validation data).

### 8.6 Files and completion

Files: `src/models/train.py`, `evaluate.py`, `predict.py`; notebooks `02_preprocessing_validation`, `03_baseline_models`, `04_model_comparison`; `reports/experiments/model_comparison.md`.

**Done when** a binary classifier and a multiclass classifier have each been selected from documented validation results and evaluated on the untouched test partition.

## 9. Anomaly detection

Anomaly detection finds observations that differ from learned normal behaviour. It does not name an attack category.

**Isolation Forest (first detector).** Fit on normal-only observations from the training split; generate anomaly scores; tune thresholds on validation data only; measure false positives on held-out normal traffic and detection of labelled attacks; record the results.

**Local Outlier Factor (second method).** Understand nearest neighbours, local density, local reachability density and the LOF score. Use `novelty=True` and fit on normal-only data, because default LOF can only score its own training set. Scale the inputs, and subsample the normal data if inference cost is too high.

**Separation of outputs.** Keep three outputs apart: the supervised classification, the anomaly score and the decision engine's output. Do not combine them until both detectors have been evaluated independently.

**Done when** threshold experiments (threshold against false-positive rate and attack recall), a false-positive analysis and a comparison with supervised detection are documented.

## 10. Explainable AI

Use SHAP (https://shap.readthedocs.io/); use `TreeExplainer` for the tree-based models. Required concepts: Shapley values, feature contributions, global importance, local explanations, summary plots and dependence plots.

**Global explanation:** most influential features, importance distribution and overall model behaviour.

**Local explanation:** predicted class, relevant feature values, each feature's contribution and direction, and a short human-readable summary.

**Design rules**

- Explain in the transformed feature space, then aggregate one-hot contributions back to the original column (all `proto_*` columns report as `proto`) so the output is readable. Keep the name mapping with the saved pipeline.
- For multiclass models SHAP values are per class; explain the predicted class.
- Record the explainer version and the background sample used.
- When an explanation cannot be produced, store “explanation unavailable” with the reason instead of omitting the field.

An explanation record can show: prediction, attack probability, main contributing feature, contribution direction (raised or lowered the attack score) and a summary sentence. These are output fields, never invented example results.

**Limitation.** SHAP explains the model's behaviour. It does not prove the underlying cause of malicious activity.

Modules: `src/explainability/shap_explainer.py` and `report_generator.py`.

**Done when** a valid prediction can receive a global or local explanation, subject to model compatibility.

## 11. Threat scoring and decision engine

### 11.1 Threat score and severity

Threat score = 100 × P(Attack | X). For the binary model this is its attack probability; for a multiclass-only path use 1 − P(Normal). It is an initial proposal and a 0–100 expression of the model's estimated probability, not a calibrated measure of security risk.

| Score | Severity |
| --: | --- |
| 0–29 | Low |
| 30–59 | Moderate |
| 60–79 | High |
| 80–100 | Critical |

The bands are provisional and must be validated against validation-set outcomes and alert volume.

### 11.2 Calibration

Evaluate reliability diagrams, Brier score, probability distributions and calibration error. Consider Platt scaling or isotonic regression. Fit any calibrator on validation data only.

### 11.3 Decision engine

**Inputs:** supervised prediction, class probabilities, anomaly score (kept as its own field and never merged into the threat score until the §9 evaluation is complete), explanation data, feature-schema validity and model metadata.

**Outputs:** prediction, attack probability, anomaly score, threat score, severity, explanation (or “unavailable”), alert recommendation, decision status, and the model, schema and preprocessing versions.

**Decision status:** `decided`, `inconclusive` or `rejected`. Use `inconclusive` (shown as “Inconclusive — requires investigation”) when required features are missing, the schema is incompatible, model outputs are unreliable, the supervised and anomaly outputs disagree beyond a validated rule, or the input lies outside the supported data distribution. Use `rejected` for records that fail schema validation, and store the rejection reason. All thresholds live in `config/` and come from validation experiments.

Module: `src/detection/decision_engine.py`.

**Done when** every accepted observation produces a structured decision record traceable to the model and feature-schema versions, and every rejected one produces a rejection record rather than silence.

## 12. Network ingestion (Tier 2)

### 12.1 Objective and tools

Convert packet captures and authorised observations into model-compatible flow records.

- **Zeek** (https://docs.zeek.org/en/current/) produces structured `conn.log` records: timestamp, endpoints, ports, protocol, service, duration, connection state and directional counters. See §4.3 for the Windows note.
- **CICFlowMeter** (https://github.com/ahlashkari/CICFlowMeter) produces a different, CIC-style feature set. Its output must not be fed to a model trained on UNSW-NB15 features; use it only with a model trained on a matching schema.
- **Scapy** is optional, for custom parsing.

### 12.2 Processing sequence

Acquire an authorised PCAP → process it → generate structured logs → parse required fields → validate each record → convert to the internal flow schema → apply the feature adapter → validate model compatibility → predict → store results. Incompatible or malformed records are quarantined with a reason, never silently dropped.

### 12.3 Internal flow schema

| Field | Description |
| --- | --- |
| `flow_id` | Deterministic hash of `capture_id`, the 5-tuple and start timestamp |
| `capture_id` | Capture the flow came from |
| `extractor_version` | Tool and version that produced the record |
| `timestamp` | Observation timestamp (UTC) |
| `source_ip`, `destination_ip` | Endpoints |
| `source_port`, `destination_port` | Ports |
| `protocol` | Transport protocol |
| `duration` | Seconds |
| `forward_packets`, `backward_packets` | Packet counts per direction |
| `forward_bytes`, `backward_bytes` | Byte counts per direction |
| `connection_state` | Extractor-native state value |

This schema is an application contract. It is not an assertion that these fields equal UNSW-NB15 features.

### 12.4 Feature compatibility

Never rename Zeek fields to UNSW-NB15 names. For every mapping document: source field, destination field, meaning, unit, direction, aggregation method, missing-value behaviour and compatibility evidence. Check these known risks first: UNSW `state` and Zeek `conn_state` use different value vocabularies; Zeek separates payload bytes (`orig_bytes`) from IP-level bytes (`orig_ip_bytes`), so confirm which matches the dataset's byte definition; and UNSW's connection-count features (`ct_*`) are window-based, so they need an aggregation stage that is itself validated.

Choose one adapter strategy per model and record it:

1. **Dataset-native:** UNSW-NB15 features supplied directly (dataset input only).
2. **Reduced schema:** retrain on the subset of UNSW-NB15 features that can be derived from the extractor with documented equivalent semantics (for example duration, protocol, service, per-direction packet and byte counts), then evaluate it and label it a reduced-schema model.
3. **Native capture dataset:** train a separate model on labelled captures from authorised lab traffic.

If semantics are incompatible, use strategy 3.

### 12.5 Capture dataset development

Record for each capture: capture ID, date, environment, traffic source, extraction version, ground-truth label and experimental conditions. Include normal traffic, benign variation, controlled lab traffic and authorised attack simulations only.

### 12.6 Live monitoring (Tier 3)

Only after Tier 2 is verified and a written authorisation note exists in `docs/`. Passive capture only, no payload storage and no automatic response.

Files: `src/ingestion/capture.py`, `flow_reader.py`, `flow_parser.py`, `schema.py`.

**Done when** PCAP processing generates valid flow records and passes compatible observations into the detection pipeline.

## 13. Backend API

Use FastAPI (https://fastapi.tiangolo.com/). The API validates requests and responses, handles errors, calls the detection service, talks to the database, reports model status and logs in a structured way. It contains no model-training code.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Health check |
| POST | `/predict` | Single prediction |
| POST | `/predict/batch` | Batch prediction |
| POST | `/explain` | Explanation generation |
| GET | `/alerts` | Alert listing |
| GET | `/alerts/{id}` | Alert details |
| PATCH | `/alerts/{id}` | Update review status, outcome and notes |
| GET | `/statistics` | Monitoring statistics |
| GET | `/models/status` | Model status |

The PATCH endpoint is new: v2.0 defined an alert review lifecycle but no way to change it.

Logical structure: `src/api/main.py`; `routes/` (`prediction.py`, `alerts.py`, `statistics.py`, `health.py`); `schemas/` (`flow.py`, `prediction.py`, `alert.py`); `services/` (`detection_service.py`, `alert_service.py`).

**Validation.** Reject missing required features, wrong types, unsupported schemas, invalid timestamps, invalid protocol values and oversized requests (set maximum body and batch sizes). Never repair incompatible records in the API layer.

**Access.** Bind to 127.0.0.1 by default. Require an API key, read from an environment variable and never committed, for state-changing endpoints. Return errors in one documented format: an HTTP status plus a JSON body of the form `{ error: { code, message, details } }`.

**Done when** a valid request yields a valid detection result and every error follows the documented format.

## 14. Database

SQLite for local deployment. Enable foreign keys, use parameterised queries only, and keep a schema-version table.

| Entity | Fields |
| --- | --- |
| Flows | flow ID, timestamp, protocol, source and destination address, prediction, threat score, model ID, schema version |
| Alerts | alert ID, flow ID, severity, category, threat score, explanation, created time, review status, outcome, investigator notes, model ID |
| Models | model ID, version, trained time, dataset version, feature-schema version, preprocessing version, artifact SHA-256, evaluation report reference |
| Captures | capture ID, source, captured time, extraction version, environment, experimental label |

A flow may produce zero or more alerts; every alert references its flow; every prediction is traceable to a model and feature-schema version.

**Idempotency.** `flow_id` is the deduplication key. Re-submitting a flow returns an explicit “already stored” result and creates no duplicate row.

**Retention.** Do not store packet payloads. Keep only the metadata needed for detection, investigation and evaluation, and document any retention period introduced later.

**Done when** detection results and alerts survive an application restart and can be retrieved through the API.

## 15. Dashboard and alert management

### 15.1 Dashboard

Use Streamlit (https://docs.streamlit.io/). All data comes from the backend, never from hardcoded demonstration values.

| Page | Shows |
| --- | --- |
| Overview | Totals (normal, suspicious, alerts), attack distribution, traffic time series, model status |
| Live Monitoring | Incoming flow records, prediction, threat score, protocol distribution, capture and processing status |
| Threat Intelligence | Attack categories and frequency, source and destination observations, severity distribution, historical trends |
| Alert Management | Alert ID, time, severity, category, related flow, explanation, review status, notes |
| Model Analytics | Accuracy, precision, recall, F1, confusion matrix, per-class performance, feature importance, SHAP |
| System Configuration | Active model and version, thresholds, data source, capture status, logging |

Requirements: show loading states and clear errors, refresh predictably, prevent duplicate submissions, make charts interpretable, and distinguish historical data from live observations. Never present an IP address as malicious merely because it appears in a suspicious observation.

### 15.2 Alerts

**Triggers (validated rules):** high threat score, critical severity, strong anomaly score, a supported attack classification, and repeated suspicious behaviour once temporal analysis exists. A model prediction is not a confirmed incident.

**Lifecycle:** `new` → `under_investigation` → `reviewed` → `closed`. v2.0 listed “Generated” and “New” as separate states; they are merged. The investigator records an outcome: `true_positive`, `false_positive`, `benign_expected` or `undetermined`.

**Alert fields:** alert ID, flow ID, timestamp, severity, predicted category, threat score, explanation, model version, review status, outcome, investigator notes.

**Done when** an investigator can open an alert, inspect its flow, understand the model output and review its explanation, and alerts are traceable, persistent and reviewable.

## 16. Testing and validation

**Unit tests (pytest):** dataset loading and validation, preprocessing, feature ordering, model inference, anomaly scoring, explanation generation, threat scoring, decision logic, flow parsing, alert generation, database operations, API validation.

**Integration tests:** dataset or PCAP → ingestion → feature validation → preprocessing → prediction → explanation → decision → alert → database → dashboard.

**Machine-learning checks:** data leakage, duplicate overlap, class imbalance, rare classes, unseen categories, missing features, invalid records, distribution shift, calibration, false-positive rate, inference latency.

**Generalisation.** Random splits overestimate performance when observations are related. Where possible test temporal separation, independent capture environments, different traffic sources and unseen observations, and report limitations plainly.

**Security tests:** input validation, request-size limits, access restrictions, secure configuration, log sanitisation, safe file handling, model-artifact integrity, database access, dependency security.

**Done when** the test suite passes and known failures are documented, not hidden.

## 17. Security and ethical boundaries

- **Passive operation.** The system observes and analyses only; it never modifies network activity.
- **Data protection.** Network metadata reveals communication patterns, device behaviour, service usage and internal structure. Capture only authorised traffic, retain the minimum, protect stored records, never publish captures, strip credentials and secrets from logs, and restrict dashboard access where appropriate.
- **Model security.** Serialised models (joblib and pickle) can execute code when loaded. Load only artifacts the project produced, verify the SHA-256 recorded in model metadata before every load, record versions, prevent unauthorised replacement, keep training metadata, and separate development and deployment artifacts.
- **API security.** Local binding, an API key for state-changing endpoints, and input and size validation (§13).
- **Operational limits.** NetSentry produces investigative signals, not verdicts (§2.2).

## 18. Deployment and documentation

**Target:** local Windows 11 application with a Python backend, FastAPI service, SQLite database, Streamlit dashboard, saved model artifacts, configuration files and logs.

**Startup sequence:** activate the environment → verify dependencies → verify model and preprocessing artifacts (including hashes) → start the backend → verify API health → start the dashboard → verify database connectivity → load a test observation → verify prediction and alert generation.

**Documentation set**

| File | Purpose |
| --- | --- |
| `README.md` | Overview, installation, usage |
| `docs/ARCHITECTURE.md` | System design and decisions |
| `docs/NETWORKING_FUNDAMENTALS.md` | Networking knowledge |
| `docs/DATASET_DICTIONARY.md` | Feature definitions and provenance |
| `docs/DATA_PREPROCESSING.md` | Data pipeline and leakage findings |
| `docs/MODEL_EXPERIMENTS.md` | Experiments |
| `docs/EVALUATION.md` | Performance evidence |
| `docs/API_DOCUMENTATION.md` | Endpoint contracts |
| `docs/SECURITY.md` | Security design and limits |
| `docs/RESEARCH_DIRECTIONS.md` | Future work |

Each experiment records objective, dataset version, feature schema, preprocessing version, model, parameters, evaluation method, results, limitations and conclusion. Make no performance claim without a supporting measurement.

**Final demonstration** shows: startup, dataset or PCAP ingestion, flow extraction, feature validation, prediction, explanation, threat scoring, alert generation, database persistence and dashboard analytics.

## 19. Research extensions (post-MVP)

- **Concept drift:** track feature and prediction distribution changes, evaluate drift detectors, define retraining policies and watch for model degradation (https://docs.evidentlyai.com/).
- **Model lifecycle:** labelled data → validation → training → evaluation → comparison → approval → versioned deployment. Never deploy a new model automatically.
- **RAG security assistant:** may reference MITRE ATT&CK (https://attack.mitre.org/), protocol documentation, incident reports, papers and procedures (https://docs.llamaindex.ai/, https://docs.trychroma.com/). It must separate observed evidence, model predictions, retrieved reference information, hypotheses and recommended steps, and must not invent evidence or declare a compromise confirmed.
- **Graph-based anomaly detection:** devices as nodes, communications as edges with frequency and byte volume. Try graph statistics before any graph neural network, and only once reliable graph data and baselines exist.

## 20. Acceptance criteria

Judge completion by actual results, not visual completeness.

**Tier 1 — MVP**

| ID | Criterion |
| --- | --- |
| AC-01 | Repository structure and control files exist (§4.2, §22) |
| AC-02 | Environment is reproducible from documented steps |
| AC-03 | Dataset acquired; provenance and checksums recorded |
| AC-04 | Dataset dictionary complete; every feature justified in or out |
| AC-05 | Preprocessing reproducible, leakage controlled, unseen categories handled |
| AC-06 | Binary classifier selected on validation and evaluated on the untouched test set |
| AC-07 | Multiclass classifier evaluated per class |
| AC-08 | Anomaly detector evaluated with documented thresholds |
| AC-09 | SHAP explanations generated |
| AC-10 | Threat scoring implemented and calibration evaluated |
| AC-11 | Decision uncertainty (inconclusive, rejected) handled |
| AC-12 | FastAPI endpoints work |
| AC-13 | SQLite persistence survives restart |
| AC-14 | Streamlit shows real application data; investigator workflow works |
| AC-15 | Unit tests pass |
| AC-16 | Dataset-path integration tests pass |
| AC-17 | Security limitations documented |
| AC-18 | Installation instructions complete; demonstration reproducible from a clean checkout |

**Tier 2 — Offline network ingestion**

| ID | Criterion |
| --- | --- |
| AC-19 | PCAP processing produces valid flow records |
| AC-20 | Field mapping documented; adapter strategy chosen and evaluated; incompatible records quarantined |
| AC-21 | PCAP-to-database integration test passes |

Tier 3 (live monitoring) is not required for the six-week acceptance.

# Part B — Multi-AI Continuation Protocol

## 21. Purpose and core rule

This protocol lets several AI agents, sessions and humans work on one repository without repeating completed work, overwriting each other's changes or losing context. The repository files are the project's durable memory: every agent reads the project state before changing anything and documents its work before stopping.

**Core rule.** The next agent must be able to answer from the repository alone: what has already been done, what evidence proves it, what remains, and exactly where to continue. If the repository cannot answer those questions, the previous session did not complete its handoff.

## 22. Control files

| File | Purpose | Changed by |
| --- | --- | --- |
| `AGENTS.md` | Permanent rules and safety constraints (§28–29) | A human-approved task only |
| `STATUS.md` | Short, current project state and latest handoff | Every session |
| `TASKS.md` | Task ledger: the single source of task state and ownership | Every session |
| `CHANGELOG.md` | Append-only record of completed work | Every completed task |
| `README.md` | Setup and usage | When setup or usage changes |
| `tests/` | Automated verification | With every functional change |
| `docs/` | Architecture, decisions, operational notes | When the design changes |
| `scripts/check_state.py` | State checker | T-000, then maintained |

**State checker.** `scripts/check_state.py` exits non-zero and explains why when it finds: an uncommitted working tree; invalid status values or duplicate task IDs; a dependency on a task that does not exist; a `done` task with no changelog entry; a session holding more than one `in_progress` task; a STATUS.md next task that disagrees with the ledger; or a stale claim (§23). If the script does not exist yet, perform these checks by hand.

**STATUS.md contents (keep it short):** current state in two or three sentences; completed task IDs; in-progress tasks with owner; blocked tasks with reasons; next recommended task; latest verification (command, date, result); active sessions; open decisions.

## 23. Start-of-session procedure

Before editing anything, the agent does the following in order:

1. Read `AGENTS.md`.
2. Read `STATUS.md`.
3. Read `TASKS.md`.
4. Read the latest `CHANGELOG.md` entry.
5. Inspect Git: current branch, `git status` and recent `git log`.
6. Run `scripts/check_state.py`, if it exists.
7. Check the active-session markers (below).
8. Review unfinished tasks (`in_progress`, `blocked`).
9. Search for existing work related to the intended task (§27).

The agent does not begin implementation until it can state: the current project state; what has been verified; which single task it will claim and why; which paths it will own; and what verification it will run.

**Session markers.** STATUS.md has an *Active sessions* list. Each line reads `OPEN | <session-id> | <agent> | <UTC timestamp> | <task ID>`. An agent adds its line when it claims a task and removes it at handoff.

- A recent marker owned by another session means that session may still be working: pick a different unowned task, or stop and report.
- A marker with no commits and no uncommitted changes for longer than the stale threshold (default four hours, adjustable in `config/`) may be treated as abandoned. Note this in STATUS.md, then continue that task or choose another.
- Uncommitted changes you did not make are never discarded. Inspect them, report them, and keep them on a separate branch if they must move.

## 24. Task ledger

### 24.1 Task record

Every task has a unique ID that is never reused, in the form `T-###`, and these fields:

| Field | Meaning |
| --- | --- |
| ID, title | Unique identifier and clear name |
| Status | One of the six values below |
| Owner, claimed at | Session ID and UTC time; empty unless `in_progress` |
| Depends on | Task IDs that must be `done` first |
| Owned paths | Files and directories this task may modify |
| Done when | Completion criteria |
| Evidence required | What proves completion (tests, reports, hashes) |
| Reference | Specification section or requirement ID |

### 24.2 Status values

| Status | Meaning |
| --- | --- |
| `todo` | Ready to be worked on |
| `in_progress` | Actively owned by exactly one session |
| `done` | Completed and verified (§25) |
| `blocked` | Needs an external change or human decision (§27) |
| `deferred` | Intentionally postponed; reason and date recorded |
| `cancelled` | No longer required; reason and date recorded |

Only these six values are valid. A task is claimable only when it is `todo` and all its dependencies are `done`. An agent holds exactly one `in_progress` task. Tasks are never deleted; their status changes.

### 24.3 Claiming a task

1. Confirm the task is claimable and nobody owns it.
2. Edit TASKS.md: set `in_progress`, the owner and the claimed-at time; add the STATUS.md session marker.
3. Commit that change alone, with a message such as `claim T-006`, before implementing. Parallel sessions use separate branches or worktrees named `session/<task-id>-<agent>`.
4. If merging produces a conflict in TASKS.md, STATUS.md or CHANGELOG.md, keep both sides' facts. Never resolve it by dropping another session's entry.

## 25. Definition of done

A task is `done` only when all seven steps are complete. This merges the specification's milestone protocol with the handoff requirements.

1. **Understand.** State the concept and its role in NetSentry.
2. **Specify.** Write down files to create or modify, dependencies, inputs, outputs, interfaces, expected behaviour and tests, in the task record, before coding.
3. **Implement** only the claimed task.
4. **Execute** the relevant component.
5. **Verify** normal cases, edge cases, invalid inputs and failure conditions. Run the tests. Record the exact commands, exit status and result counts, plus the commit hash and the hashes of any dataset or model involved.
6. **Document.** Update the relevant documents and record limitations.
7. **Record and commit.** Set the task to `done` in TASKS.md, append the CHANGELOG entry, refresh STATUS.md and create a Git checkpoint.

A task with unrun tests or missing evidence is not done. For machine-learning tasks the evidence includes the experiment record (§8.2), and every reported number must come from an executed run whose output is saved under `reports/`.

## 26. Handoff and changelog

End every session with one handoff report. It replaces both the protocol's handoff template and the specification's completion report. The blank template is in §30.

**Handoff report fields:** session, agent, date (UTC), task ID and objective, files inspected, files created, files modified, implementation summary, tests and verification (exact commands and actual results), decisions, known limitations, blocked status, remaining work, next recommended task, required human action, continuation note.

Write the report into STATUS.md (latest handoff) and keep a copy in the CHANGELOG entry. Do not use generic success statements; state what was run and what happened.

**CHANGELOG.md** is append-only. Each completed task gets one entry headed `## YYYY-MM-DD — T-### — title`, followed by: session, changes, verification, commit hash and remaining work. Corrections are new entries that reference the earlier one.

## 27. Repeated work, ownership, blocking and communication

**Avoid repeated work.** Before implementing, search TASKS.md for an equivalent task, the repository for existing functionality, the tests for existing coverage and Git history for earlier attempts. Do not repeat work that is already done, has equivalent functionality, is covered by tests or is owned by another session.

**File ownership.** Modify only the paths the task owns. Shared files (TASKS.md, STATUS.md, CHANGELOG.md, `requirements.txt`, `config/`) may be touched by any task, but only for the lines that task needs, and the change is documented. A defect or improvement outside the task becomes a new `todo` task, not a drive-by fix. An interface change that affects other tasks is recorded as a decision and the dependent tasks are updated.

**Blocking.** Mark a task `blocked` only when progress genuinely requires an external change or human decision and safe alternatives are exhausted. Record what blocks it, what was tried, what decision or action is needed and from whom, and which work can continue meanwhile. Then claim another unblocked task.

**Communication.** The repository is the only durable channel: ledger, status, changelog, tests, evidence and the next-task note. Nothing important lives only in a chat window.

## 28. Safe implementation rules

These rules apply to every session and are copied into AGENTS.md.

- Preserve changes made by others. Never revert, overwrite or discard work you did not make.
- Avoid destructive Git commands (`reset --hard`, `clean -fd`, force-push, branch deletion) unless a human explicitly approves them.
- Treat raw datasets, raw captures and raw evidence as immutable or append-only.
- Use explicit UTC dates (ISO 8601) and record sources. Record SHA-256 hashes of datasets, captures and model artifacts.
- Never invent metrics, results, sources or claims about standards. Never report an unexecuted experiment as completed.
- Keep evidence states separate in alerts, documents and reports: **observed** (measured in data or logs), **predicted** (model output), **inferred**, **hypothesised** and **recommended**. Never present a prediction as an observation.
- Fail closed. When inputs are invalid or evidence is incomplete, return `inconclusive` or `rejected` rather than guess.
- Use only authorised network data. Never commit credentials or private captures.

## 29. Agent contract (content of AGENTS.md)

This section, together with §28, is placed in the repository as `AGENTS.md`. It applies to every AI agent, including Codex.

**Authority.** This specification is the source of truth. Do not silently change scope, architecture, feature definitions or priorities. If a technical conflict arises, explain it, record it under *Open decisions* and propose the smallest justified correction.

**Inspect before changing.** Inspect the repository structure, read the relevant documents and related modules, identify existing functionality and dependencies, and decide whether the change affects other components. Never overwrite existing work without understanding it.

**Implementation discipline.** One task at a time. Do not build future features early, add unnecessary dependencies or abstraction, or present placeholder functionality as complete. Keep modules independently testable, follow existing naming and preserve existing interfaces unless a change is justified.

**Machine-learning discipline.** Never train on, tune against or select with the official test partition. Never fit preprocessing on test data. Never resample before splitting. Never treat fields from different sources as equivalent without verifying their semantics. Never invent metrics or report unexecuted experiments. Keep model and preprocessing compatible. Record seeds and configurations.

**Security discipline.** No automatic blocking. No testing on unauthorised networks. No exposure of private captures. No committed credentials. No loading of untrusted model artifacts. No payload storage without a documented requirement. Do not suppress security-related errors.

**Testing discipline.** Every functional change has tests. Run the relevant unit and integration tests, report the actual outcomes, explain failures, and claim success only after verification.

**Documentation discipline.** Update documentation when a module is added, an interface changes, a dependency is added, a feature schema changes, a model changes, a design decision is made or a limitation is found.

**Reporting.** End every session with the handoff report from §26.

## 30. Pre-handoff checklist and handoff template

**Checklist**

- ☐ Read the instructions and the current state
- ☐ Claimed exactly one task, and committed the claim
- ☐ Checked for existing work
- ☐ Changed only owned files, and documented any shared-file edits
- ☐ Added or updated tests
- ☐ Ran verification and recorded exact commands and results
- ☐ Updated TASKS.md, STATUS.md and CHANGELOG.md
- ☐ Documented limitations and the next task
- ☐ Removed my active-session marker
- ☐ Left the repository resumable: a fresh agent can answer what is done, what proves it, what remains and where to continue

**Handoff template**

```
Session:
Agent:
Date (UTC):
Task ID and objective:
Files inspected:
Files created:
Files modified:
Implementation summary:
Tests and verification (exact commands, actual results):
Decisions:
Known limitations:
Blocked status:
Remaining work:
Next recommended task:
Required human action:
Continuation note: Read AGENTS.md, STATUS.md, TASKS.md and the latest CHANGELOG.md entry before editing.
```

# Part C — Seed task ledger

## 31. Initial tasks

Copy this table into TASKS.md during T-000. All tasks start as `todo`. Week mapping: Week 1 = T-000 to T-003; Week 2 = T-004 to T-006; Week 3 = T-007 to T-010; Week 4 = T-011 to T-014; Week 5 = T-015 to T-019; Week 6 = T-020 to T-024. The plan assumes about 2–3 focused hours a day. If a milestone is incomplete, extend it; never remove validation to meet the calendar. Week 5 carries the most risk (Zeek runtime on Windows, API, database and integration tests together), so be ready to split it.

| ID | Title | Depends on | Owned paths | Done when |
| --- | --- | --- | --- | --- |
| T-000 | Bootstrap repository and control files | none | repo root files, `config/`, `scripts/`, `.gitignore` | Layout matches §4.2; AGENTS.md, STATUS.md, TASKS.md, CHANGELOG.md created from this document; virtual environment and `requirements.txt` work; `check_state.py` passes; first commit made |
| T-001 | Networking fundamentals notes | T-000 | `docs/NETWORKING_FUNDAMENTALS.md` | Packet-to-flow explanation written; Wireshark inspection of authorised traffic described (§5) |
| T-002 | Acquire and document UNSW-NB15 | T-000 | `data/raw/` (untracked), `docs/DATASET_DICTIONARY.md` | Three files present; source, date, sizes, release and SHA-256 recorded; actual row counts compared with §6.1 |
| T-003 | Dataset reconnaissance notebook | T-002 | `notebooks/01_*`, `docs/DATASET_DICTIONARY.md` | All ten outputs of §6.4 produced; dictionary complete |
| T-004 | Dataset loader and validator | T-002 | `src/data/`, `tests/unit/` | Loader validates structure, quarantines bad rows, tests pass |
| T-005 | Leakage and duplicate investigation | T-003 | `docs/DATA_PREPROCESSING.md`, `notebooks/02_*` | Leakage candidates, duplicate overlap and partition shift documented; feature in/out decisions justified |
| T-006 | Preprocessing pipeline and splits | T-004, T-005 | `src/features/`, `config/`, `tests/unit/` | Pipeline fitted on training only and persisted with schema version; split indices stored; unseen-category and feature-order tests pass |
| T-007 | Evaluation module | T-006 | `src/models/evaluate.py`, `tests/unit/` | All §8.3 metrics implemented and tested on known inputs |
| T-008 | Baseline models (Logistic Regression, Decision Tree) | T-007 | `src/models/train.py`, `notebooks/03_*`, `reports/experiments/` | Experiment records saved with seeds and validation metrics |
| T-009 | Random Forest, XGBoost and binary model selection | T-008 | `src/models/`, `notebooks/04_*`, `reports/experiments/model_comparison.md`, `models/` | Rationale written from validation; selected model scored once on the test set; artifact hash recorded |
| T-010 | Multiclass models and uncertainty rule | T-009 | `src/models/`, `reports/experiments/`, `models/` | Per-class metrics and confusion matrix; rare-class analysis; uncertainty threshold set on validation |
| T-011 | Anomaly detection (Isolation Forest, LOF) | T-006 | `src/detection/`, `reports/experiments/` | Threshold-versus-FPR-and-recall table; false-positive analysis; comparison with the supervised model |
| T-012 | SHAP explainer | T-009 | `src/explainability/`, `tests/unit/` | Global and local explanations with one-hot aggregation; “unavailable” path tested |
| T-013 | Calibration and threat scoring | T-009 | `src/detection/`, `config/`, `tests/unit/` | Reliability diagram and Brier score reported; calibrator fitted on validation; bands validated |
| T-014 | Decision engine | T-010, T-011, T-012, T-013 | `src/detection/decision_engine.py`, `tests/unit/` | Decided, inconclusive and rejected records produced with version traceability |
| T-015 | Flow schema and parser | T-006 | `src/ingestion/schema.py`, `flow_parser.py`, `tests/unit/` | Fixture records parsed; malformed records quarantined with reasons |
| T-016 | PCAP and Zeek pipeline with compatibility adapter | T-015 | `src/ingestion/`, `docs/` | Zeek runtime decided; field mapping documented; adapter strategy chosen and evaluated (§12.4) |
| T-017 | SQLite persistence layer | T-014 | `src/alerts/`, `src/utils/`, `tests/unit/` | Schema and idempotent inserts work; data survives restart |
| T-018 | FastAPI service | T-014, T-017 | `src/api/`, `docs/API_DOCUMENTATION.md`, `tests/unit/` | All §13 endpoints work; validation and error format tested |
| T-019 | Integration tests | T-016, T-018 | `tests/integration/` | Dataset-to-database and PCAP-to-database paths pass |
| T-020 | Streamlit dashboard | T-018 | `src/dashboard/` | Six pages show backend data; loading and error states work |
| T-021 | Alert management workflow | T-020 | `src/alerts/`, `src/dashboard/` | Investigator can open an alert, see its flow and explanation, and update status, outcome and notes |
| T-022 | Security review | T-019 | `docs/SECURITY.md`, `tests/` | §16 security tests run; model-hash verification, local binding and log sanitisation verified |
| T-023 | Documentation and deployment instructions | T-021 | `README.md`, `docs/` | Clean-checkout installation works; every document in §18 present |
| T-024 | End-to-end demonstration and acceptance check | T-022, T-023 | `reports/`, `STATUS.md` | Every Tier 1 and Tier 2 criterion in §20 checked with evidence |

# Appendix A — Refinement log

## A.1 Changes to the specification (v2.0 to v3.0)

| Area | Change | Reason |
| --- | --- | --- |
| Scope | Introduced delivery tiers 1, 2, 3 and R (§2.1); acceptance criteria split by tier (§20) | v2.0 listed PCAP ingestion as advanced but scheduled and required it |
| Requirements | Added FR-021 to FR-023; FR-016 raised to High; tier column added | Integrity checking, deduplication and alert review were implied but not required |
| Repository | Added control files, `config/` and `scripts/check_state.py`; unified document names under `docs/` | v2.0 spelled the networking notes differently in §8.3 and §26 |
| Notebooks | Added `02_preprocessing_validation` | v2.0 numbered 01, 03, 04 with no 02 |
| Windows | Noted that Zeek is normally run on Linux or macOS, and that Scapy needs Npcap | Specification targets Windows 11 but relied on Zeek |
| Dataset | Added checksum recording and a check of partition class-proportion differences (§6.1) | Official partitions are not random halves, which changes how the test score reads |
| Preprocessing | Rare-category grouping, seeded and persisted splits, row-hash overlap check; test partition used only for final candidates | Reproducibility and leakage control |
| Imbalance | Class weights first; SMOTE only through imbalanced-learn's Pipeline; SMOTENC for one-hot data | scikit-learn's Pipeline cannot resample; SMOTE on one-hot columns gives fractional categories |
| Model selection | Rationale written from validation before viewing test results | Prevents test-set influence |
| Anomaly detection | LOF must use `novelty=True` and be fit on normal data; thresholds tuned on validation | Default LOF cannot score unseen data |
| SHAP | Explain in transformed space and aggregate one-hot features; per-class handling; “unavailable” state | One-hot features otherwise make explanations unreadable |
| Threat score | Defined the multiclass case as 1 − P(Normal); calibrator fitted on validation; anomaly score kept separate | v2.0 left these undefined |
| Decision engine | Defined `decided`, `inconclusive` and `rejected` statuses | v2.0 required uncertainty handling without defining states |
| Ingestion | Added `flow_id`, `capture_id` and `extractor_version`; three adapter strategies; named concrete Zeek and UNSW mismatches; CICFlowMeter output restricted to matching models | Prevents silent schema mismatch |
| API | Added PATCH `/alerts/{id}`, localhost binding, API key, size limits and one error format | Lifecycle had no update path; v2.0 asked for restricted access without specifying it |
| Database | Deterministic deduplication key, foreign keys, schema-version table, outcome field | v2.0 required no uncontrolled duplicates without a mechanism |
| Alerts | Merged “Generated” and “New”; added investigator outcome values | Redundant state; outcome was undefined |
| Security | Hash verification before every model load | Serialised models can execute code on load |
| Wording | Removed repetition between principles, milestone protocol and agent contract; generalised “Codex” to any AI agent | The same rules appeared three times |

## A.2 Changes to the continuation protocol

| Area | Change | Reason |
| --- | --- | --- |
| Start procedure | Fixed the garbled §2 lead-in; added Git branch check and a search-for-existing-work step | The original introduction and list did not match |
| Session marker | Defined the undefined OPEN marker as an active-sessions list with a stale threshold | “OPEN marker” and “session marker” had no definition |
| Parallel work | Added claim commits, session branches or worktrees and conflict rules | The protocol promised parallel work but defined no claim or merge mechanism |
| State checker | Specified what `check_state.py` checks | “State checker, if one exists” had no content |
| Task records | Added field table, ID rules, claim rules and transition rules | The original listed fields without a format |
| Done | Merged the seven-step milestone protocol with the protocol's completion list; required hashes and commit IDs as evidence | Two overlapping definitions of done |
| Handoff | Merged the §15 template, the closing template and the specification's ten-point completion report into one | Three overlapping handoff formats |
| Checklist | Merged the checklist's questions and checkboxes into one list; added claim commit and marker removal | The same items appeared twice |
| Safety rules | Rewrote for this project: no invented metrics, evidence states observed/predicted/inferred/hypothesised/recommended, hashes for datasets and models, fail closed to inconclusive | The original rules referred to regulatory claims, which NetSentry does not make |
| Integration | Added Part C so the protocol operates on real tasks | Protocol and specification were not connected |

## A.3 Decisions that need a human answer

1. **Tier 2 in the six-week plan.** This version keeps offline PCAP ingestion in Week 5. If time is short, move it to a follow-on phase and mark AC-19 to AC-21 as deferred.
2. **Zeek runtime on Windows.** Choose WSL2, Docker or a Linux VM, or drop Zeek in favour of a Scapy-based extractor. Decide in T-016.
3. **Adapter strategy.** The choice between a reduced-schema model and a native capture dataset depends on T-016 evidence.
4. **Severity bands and thresholds.** The 0–29, 30–59, 60–79 and 80–100 bands, the uncertainty thresholds and the disagreement rule are provisional until validated.
5. **Stale-session threshold.** The four-hour default is an assumption; adjust it to how long your sessions actually run.
6. **Pinned dependency versions.** Choose and record them in T-000 after checking compatibility with Python 3.12.
