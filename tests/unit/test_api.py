from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_health():
    r = client.get("/")
    assert r.status_code == 200 and r.json()["status"] == "ok"

def test_predict_valid_and_error_format():
    r = client.post("/predict", json={"flow": {"dur": 0.5, "proto": "tcp", "service": "http", "state": "FIN", "spkts": 10, "sbytes": 1000}})
    assert r.status_code == 200
    body = r.json()
    assert "decision_status" in body and "threat_score" in body
    # Invalid: missing required features -> rejected with documented error format
    r2 = client.post("/predict", json={"flow": {}})
    assert r2.status_code == 422
    assert "error" in r2.json() and "code" in r2.json()["error"]

def test_alerts_and_statistics_endpoints():
    assert client.get("/statistics").status_code == 200
    assert client.get("/alerts").status_code == 200
    assert client.get("/models/status").status_code == 200
    r = client.get("/alerts/NONEXISTENT")
    assert r.status_code == 404 and "error" in r.json()
