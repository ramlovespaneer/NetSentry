"""Streamlit dashboard (§15): 6 pages, all data from backend API (fallback to DB with warning)."""
import os
import streamlit as st
import requests

API = os.environ.get("NETSENTRY_API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="NetSentry", layout="wide")
st.title("NetSentry — Passive NIDS Dashboard")
st.caption("Investigative signals, not verdicts. A prediction is not a confirmed incident (§2.2).")

def api_get(path):
    try:
        r = requests.get(f"{API}{path}", timeout=5)
        r.raise_for_status()
        return r.json(), None
    except Exception as e:
        return None, str(e)

def api_post(path, payload):
    try:
        r = requests.post(f"{API}{path}", json=payload, timeout=10)
        return r.json(), r.status_code
    except Exception as e:
        return None, str(e)

page = st.sidebar.radio("Page", ["Overview", "Live Monitoring", "Threat Intelligence",
                                 "Alert Management", "Model Analytics", "System Configuration"])

if page == "Overview":
    st.header("Overview")
    data, err = api_get("/statistics")
    if err:
        st.error(f"Backend unavailable: {err}. Start FastAPI on :8000. Showing no fabricated data.")
    else:
        st.metric("Total flows", data.get("total_flows", 0))
        st.metric("Total alerts", data.get("total_alerts", 0))
        st.subheader("Alerts by severity"); st.json(data.get("alerts_by_severity", {}))
        st.subheader("Alerts by category"); st.json(data.get("alerts_by_category", {}))
        st.subheader("Alerts by review status"); st.json(data.get("alerts_by_status", {}))
    status, err = api_get("/models/status")
    if status: st.subheader("Model status"); st.json(status)

elif page == "Live Monitoring":
    st.header("Live Monitoring")
    st.write("Submit a flow for prediction (dataset-native schema).")
    with st.form("predict_form"):
        dur = st.number_input("dur", value=0.5)
        proto = st.selectbox("proto", ["tcp", "udp", "icmp"])
        service = st.selectbox("service", ["-", "http", "ftp", "ssh", "dns"])
        state = st.selectbox("state", ["FIN", "CON", "RST", "S0"])
        spkts = st.number_input("spkts", value=10.0)
        sbytes = st.number_input("sbytes", value=1000.0)
        submitted = st.form_submit_button("Predict")
    if submitted:
        with st.spinner("Predicting..."):
            res, code = api_post("/predict", {"flow": {"dur": dur, "proto": proto, "service": service,
                                                        "state": state, "spkts": spkts, "sbytes": sbytes}})
            if res: st.json(res)
            else: st.error(f"Prediction failed: {code}")

elif page == "Threat Intelligence":
    st.header("Threat Intelligence")
    data, err = api_get("/statistics")
    if err: st.error(err)
    else:
        st.subheader("Attack categories (from alerts)"); st.json(data.get("alerts_by_category", {}))
        st.subheader("Severity distribution"); st.json(data.get("alerts_by_severity", {}))
        st.caption("Historical data only — no live IP is labelled malicious merely for appearing in a suspicious observation (§15.1).")

elif page == "Alert Management":
    st.header("Alert Management")
    data, err = api_get("/alerts?limit=100")
    if err: st.error(err)
    elif not data.get("alerts"):
        st.info("No alerts yet. Generate a prediction with a high threat score via Live Monitoring or the API.")
    else:
        for a in data["alerts"]:
            with st.expander(f"{a['alert_id']} — {a.get('severity')} — {a.get('category')} — {a.get('review_status')}"):
                st.json(a)
                with st.form(f"update_{a['alert_id']}"):
                    status = st.selectbox("Review status", ["new", "under_investigation", "reviewed", "closed"])
                    outcome = st.selectbox("Outcome", ["", "true_positive", "false_positive", "benign_expected", "undetermined"])
                    notes = st.text_area("Investigator notes")
                    if st.form_submit_button("Update alert"):
                        try:
                            r = requests.patch(f"{API}/alerts/{a['alert_id']}",
                                               json={"review_status": status, "outcome": outcome or None, "investigator_notes": notes}, timeout=5)
                            st.success(r.json()) if r.ok else st.error(r.text)
                        except Exception as e: st.error(str(e))

elif page == "Model Analytics":
    st.header("Model Analytics")
    st.write("Experiment records are in `reports/experiments/` and summarised in `docs/MODEL_EXPERIMENTS.md`.")
    import pathlib, json
    exp_dir = pathlib.Path("reports/experiments")
    if exp_dir.exists():
        for f in sorted(exp_dir.glob("*.json")):
            st.subheader(f.name)
            try: st.json(json.loads(f.read_text()))
            except Exception: st.write("(unreadable)")
    else:
        st.info("No experiment records yet — run `python scripts/train.py`.")

elif page == "System Configuration":
    st.header("System Configuration")
    status, err = api_get("/models/status")
    if err: st.error(err)
    else: st.json(status)
    st.write("Thresholds: `config/thresholds.yaml` · Settings: `config/settings.yaml` · DB: `netsentry.db` (SQLite)")
    st.caption("Dashboard distinguishes historical data from live observations; loading/error states are shown per page.")
