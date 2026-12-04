"""Anomaly detection (§9): Isolation Forest + LOF (novelty=True, fit on normal only)."""
from __future__ import annotations
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from ..features.preprocessing import build_preprocessor, ensure_feature_columns

class AnomalyDetector:
    def __init__(self, contamination: float = 0.05, seed: int = 42):
        self.contamination = contamination; self.seed = seed
        self.preprocessor = build_preprocessor(scaled=True)
        self.iso = IsolationForest(contamination=contamination, random_state=seed)
        self.lof = LocalOutlierFactor(n_neighbors=20, novelty=True, contamination=contamination)
        self.fitted = False

    def fit(self, normal_df):
        X = self.preprocessor.fit_transform(ensure_feature_columns(normal_df))
        self.iso.fit(X); self.lof.fit(X); self.fitted = True
        return self

    def score(self, df) -> dict:
        """Return per-row anomaly scores in [0,1] (higher = more anomalous) + raw labels."""
        if not self.fitted:
            raise RuntimeError("AnomalyDetector not fitted")
        X = self.preprocessor.transform(ensure_feature_columns(df))
        iso_raw = self.iso.decision_function(X)  # higher = normal
        lof_raw = self.lof.decision_function(X)
        # Normalise to 0-1 via sigmoid-like scaling for decision engine comparability
        iso_score = 1 / (1 + np.exp(iso_raw))
        lof_score = 1 / (1 + np.exp(lof_raw))
        combined = (iso_score + lof_score) / 2
        return {"isolation_forest_score": iso_score.tolist(),
                "lof_score": lof_score.tolist(),
                "anomaly_score": combined.tolist(),
                "iso_label": self.iso.predict(X).tolist(),
                "lof_label": self.lof.predict(X).tolist()}

def threshold_sweep(y_true_binary, scores, thresholds=None):
    """Threshold vs FPR and attack recall (§9 done-when). y_true: 1=attack."""
    thresholds = thresholds or [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    y = np.asarray(y_true_binary); s = np.asarray(scores)
    rows = []
    for t in thresholds:
        pred = (s >= t).astype(int)
        tp = int(((y == 1) & (pred == 1)).sum()); fn = int(((y == 1) & (pred == 0)).sum())
        fp = int(((y == 0) & (pred == 1)).sum()); tn = int(((y == 0) & (pred == 0)).sum())
        rows.append({"threshold": t, "attack_recall": tp / max(1, tp + fn),
                     "false_positive_rate": fp / max(1, fp + tn), "TP": tp, "FP": fp, "TN": tn, "FN": fn})
    return rows
