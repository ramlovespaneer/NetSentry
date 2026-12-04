"""Calibration (§11.2): Platt/isotonic fitted on validation only."""
from __future__ import annotations
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from ..models.evaluate import calibration_error
from sklearn.metrics import brier_score_loss

def calibrate_on_validation(base_model, X_val, y_val, method: str = "sigmoid"):
    """Wrap base model; cv='prefit' semantics via CalibratedClassifierCV on val data."""
    cal = CalibratedClassifierCV(base_model, method=method, cv="prefit")
    cal.fit(X_val, y_val)
    return cal

def calibration_report(y_true, y_score) -> dict:
    return {"brier_score": float(brier_score_loss(y_true, y_score)),
            "calibration_error_ece": float(calibration_error(y_true, y_score)),
            "mean_predicted": float(np.mean(y_score)), "mean_observed": float(np.mean(y_true))}
