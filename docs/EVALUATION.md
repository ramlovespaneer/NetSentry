# Evaluation (§8.3, §16)
Metrics: confusion matrix, accuracy, precision, recall, F1, macro/weighted F1, per-class P/R, ROC-AUC, PR-AUC (OvR multiclass), FPR, calibration (Brier, ECE, reliability), latency (median/p95 via scripts/benchmark.py).
Anomaly: threshold-vs-FPR/recall sweep (src/detection/anomaly.py), false-positive analysis, comparison with supervised — see reports/experiments/.
Generalisation limits: random splits overestimate when observations are related; official test partition is not a random half (§6.1); report limitations plainly.
