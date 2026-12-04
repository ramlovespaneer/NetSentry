from src.explainability.shap_explainer import aggregate_one_hot, explain_prediction
from src.explainability.report_generator import render_explanation
import numpy as np

def test_aggregate_one_hot():
    agg = aggregate_one_hot(["cat__proto_tcp", "cat__proto_udp", "num__dur"], np.array([1.0, 2.0, 0.5]))
    assert agg["proto"] == 3.0 and agg["num__dur"] == 0.5

def test_explain_unavailable_path():
    # Bundle with no shap model should return unavailable, not crash
    bundle = {"preprocessor": None, "model": None}
    import pandas as pd
    out = explain_prediction(bundle, pd.DataFrame([{"dur": 1}]))
    assert out["explanation"] == "explanation unavailable"

def test_render():
    s = render_explanation("1", 0.9, {"explanation": "explanation unavailable", "reason": "test"})
    assert "Explanation unavailable" in s
