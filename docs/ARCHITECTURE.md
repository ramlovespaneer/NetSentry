# Architecture (§4, §18)
Layers: Data sources -> ingestion -> feature processing -> detection -> explainability -> decision -> persistence -> API -> dashboard. Layers communicate only through documented interfaces.
- `src/data/` ingestion (load/validate/quarantine, synthetic demo generator)
- `src/features/` feature processing (schema, preprocessing, splits) — fit on train only
- `src/models/` + `src/detection/` detection (supervised + anomaly, kept separate until evaluated)
- `src/explainability/` SHAP (TreeExplainer, one-hot aggregation)
- `src/detection/decision_engine.py` decision (decided/inconclusive/rejected)
- `src/alerts/` + `src/utils/db.py` persistence (SQLite, idempotent flow_id)
- `src/api/` FastAPI (no training code), `src/dashboard/` Streamlit (backend data only)
- `src/utils/` shared (config, hashing, logging, db)
Decisions: reduced-schema adapter for Zeek (see FLOW_MAPPING.md); synthetic demo fallback clearly labelled; localhost binding.
