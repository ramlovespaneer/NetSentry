from src.models.evaluate import binary_metrics, multiclass_metrics, calibration_error

def test_binary_metrics_known():
    m = binary_metrics([0, 0, 1, 1], [0, 1, 1, 1], [0.1, 0.4, 0.9, 0.8])
    assert m["TP"] == 2 and m["FP"] == 1 and m["TN"] == 1 and m["FN"] == 0
    assert abs(m["precision"] - 2/3) < 1e-6
    assert m["recall"] == 1.0

def test_multiclass_metrics():
    m = multiclass_metrics(["Normal", "DoS", "Normal"], ["Normal", "DoS", "DoS"])
    assert m["accuracy"] == 2/3
    assert "Normal" in m["per_class"]

def test_calibration_error_perfect():
    assert calibration_error([0, 1], [0.0, 1.0]) == 0.0
