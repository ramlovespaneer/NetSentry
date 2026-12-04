"""Evaluation metrics (§8.3) — all implemented from first principles + sklearn."""
from __future__ import annotations
import numpy as np
from sklearn.metrics import (accuracy_score, confusion_matrix, precision_score,
                             recall_score, f1_score, roc_auc_score, average_precision_score,
                             brier_score_loss)

def confusion_counts(y_true, y_pred) -> dict:
    labels = sorted(set(y_true) | set(y_pred))
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    return {"labels": [str(x) for x in labels], "matrix": cm.tolist()}

def binary_metrics(y_true, y_pred, y_score=None) -> dict:
    y_true = np.asarray(y_true); y_pred = np.asarray(y_pred)
    tn = int(((y_true == 0) & (y_pred == 0)).sum()); fp = int(((y_true == 0) & (y_pred == 1)).sum())
    fn = int(((y_true == 1) & (y_pred == 0)).sum()); tp = int(((y_true == 1) & (y_pred == 1)).sum())
    out = {"TP": tp, "TN": tn, "FP": fp, "FN": fn,
           "accuracy": float(accuracy_score(y_true, y_pred)),
           "precision": float(precision_score(y_true, y_pred, zero_division=0)),
           "recall": float(recall_score(y_true, y_pred, zero_division=0)),
           "f1": float(f1_score(y_true, y_pred, zero_division=0)),
           "false_positive_rate": float(fp / max(1, fp + tn))}
    if y_score is not None:
        try: out["roc_auc"] = float(roc_auc_score(y_true, y_score))
        except Exception: out["roc_auc"] = None
        try: out["pr_auc"] = float(average_precision_score(y_true, y_score))
        except Exception: out["pr_auc"] = None
        try: out["brier_score"] = float(brier_score_loss(y_true, y_score))
        except Exception: pass
    return out

def multiclass_metrics(y_true, y_pred, y_score=None, labels=None) -> dict:
    out = {"accuracy": float(accuracy_score(y_true, y_pred)),
           "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
           "weighted_f1": float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
           "per_class": {}}
    prec = precision_score(y_true, y_pred, average=None, zero_division=0)
    rec = recall_score(y_true, y_pred, average=None, zero_division=0)
    f1 = f1_score(y_true, y_pred, average=None, zero_division=0)
    uniq = labels if labels is not None else sorted(set(y_true) | set(y_pred))
    for i, lab in enumerate(uniq):
        out["per_class"][str(lab)] = {"precision": float(prec[i]), "recall": float(rec[i]), "f1": float(f1[i])}
    out["confusion"] = confusion_counts(y_true, y_pred)
    if y_score is not None:
        try: out["roc_auc_ovr"] = float(roc_auc_score(y_true, y_score, multi_class="ovr", average="macro"))
        except Exception: out["roc_auc_ovr"] = None
        try: out["pr_auc_ovr"] = float(average_precision_score(y_true, y_score, average="macro"))
        except Exception: out["pr_auc_ovr"] = None
    return out

def calibration_error(y_true, y_score, n_bins: int = 10) -> float:
    y_true = np.asarray(y_true, dtype=float); y_score = np.asarray(y_score, dtype=float)
    bins = np.linspace(0, 1, n_bins + 1); ece = 0.0
    for i in range(n_bins):
        mask = (y_score > bins[i]) & (y_score <= bins[i + 1]) if i > 0 else (y_score >= bins[i]) & (y_score <= bins[i + 1])
        if mask.sum() == 0: continue
        ece += abs(y_true[mask].mean() - y_score[mask].mean()) * mask.mean()
    return float(ece)

def latency_benchmark(predict_fn, X, n_repeats: int = 5) -> dict:
    import time
    times = []
    for _ in range(n_repeats):
        t0 = time.perf_counter(); predict_fn(X); times.append((time.perf_counter() - t0) * 1000)
    arr = np.array(times)
    return {"median_ms": float(np.median(arr)), "p95_ms": float(np.percentile(arr, 95)),
            "mean_ms": float(arr.mean()), "n_repeats": n_repeats, "batch_size": int(len(X))}
