# NetSentry

Machine-learning-assisted Network Intrusion Detection System (NIDS) — passive detection and investigation platform. Analyses network flows, classifies attacks, scores severity, explains predictions, and gives investigators a dashboard. **Investigative signals, not verdicts** — it does not block traffic or replace a SIEM/firewall/EDR.

Master specification: `NetSentry — Master Specification and Multi-AI Continuation Protocol (v3.0).md` (source of truth). Agent rules: `AGENTS.md`. Task ledger: `TASKS.md`. Status/handoff: `STATUS.md`.

## Quick start (Windows 11 / Linux, Python 3.12 target)

```bash
git clone <repo> && cd NetSentry
python -m venv .venv && .venv\Scripts\activate   # Windows; `source .venv/bin/activate` on Linux
pip install -r requirements.txt

# 1. (Optional) Place real UNSW-NB15 CSVs in data/raw/ — see docs/DATASET_DICTIONARY.md
#    Without them, a deterministic synthetic demo dataset is used and labelled as such everywhere.
python scripts/download_dataset.py   # records provenance/SHA-256 if files present

# 2. Train (validation selection + single test evaluation; writes reports/experiments/)
python scripts/train.py

# 3. Run API (localhost only) + dashboard
python -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000
streamlit run src/dashboard/app.py --server.port 8501
# Open http://127.0.0.1:8501 — Live Monitoring page submits a flow; Alert Management reviews alerts.

# 4. Verify
python -m pytest tests/ -q
python scripts/check_state.py
python scripts/benchmark.py
```

API examples:
```bash
curl http://127.0.0.1:8000/
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"flow":{"dur":0.5,"proto":"tcp","service":"http","state":"FIN","spkts":10,"sbytes":1000}}'
curl http://127.0.0.1:8000/alerts
curl http://127.0.0.1:8000/statistics
```
Set `NETSENTRY_API_KEY` env var to require an API key for state-changing endpoints (never commit it).

## Layout
`src/` (data, features, models, detection, explainability, ingestion, alerts, api, dashboard, utils) · `config/` · `data/` (raw untracked) · `models/` (artifacts + SHA-256 metadata) · `reports/experiments/` · `tests/` · `docs/` · `notebooks/` · `scripts/`

## Documentation
`docs/ARCHITECTURE.md`, `NETWORKING_FUNDAMENTALS.md`, `DATASET_DICTIONARY.md`, `DATA_PREPROCESSING.md`, `MODEL_EXPERIMENTS.md`, `EVALUATION.md`, `API_DOCUMENTATION.md`, `SECURITY.md`, `FLOW_MAPPING.md`, `RESEARCH_DIRECTIONS.md`

## Safety
Passive only. Authorised traffic only. No payload storage. Model artifacts verified by SHA-256 before loading. See `docs/SECURITY.md`.
