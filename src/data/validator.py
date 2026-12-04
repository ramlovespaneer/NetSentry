"""Dataset validation & quarantine (§3.2 reliability: reject/quarantine, never silently repair)."""
from __future__ import annotations
import pandas as pd
from ..features.schema import MODEL_FEATURES, TARGET_BINARY, TARGET_MULTICLASS

def validate_dataframe(df: pd.DataFrame) -> dict:
    report = {
        "rows": int(len(df)),
        "columns": list(df.columns),
        "missing_per_column": {c: int(df[c].isna().sum()) for c in df.columns},
        "duplicate_rows": int(df.duplicated().sum()),
        "has_binary_target": TARGET_BINARY in df.columns,
        "has_multiclass_target": TARGET_MULTICLASS in df.columns,
        "missing_model_features": [c for c in MODEL_FEATURES if c not in df.columns],
    }
    if TARGET_BINARY in df.columns:
        report["binary_values"] = sorted([str(v) for v in df[TARGET_BINARY].dropna().unique()])[:20]
        report["binary_distribution"] = df[TARGET_BINARY].value_counts(dropna=False).to_dict()
    if TARGET_MULTICLASS in df.columns:
        # Normalise whitespace for reporting only; do not silently repair training data
        report["attack_cat_values"] = sorted([str(v) for v in df[TARGET_MULTICLASS].dropna().unique()])
        report["attack_cat_distribution"] = df[TARGET_MULTICLASS].value_counts(dropna=False).to_dict()
    return report

def quarantine_invalid(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split into (valid, quarantined). Quarantine reasons are kept in a 'quarantine_reason' column.

    Rules: rows missing both targets, rows with invalid binary label (not 0/1),
    rows where every model feature is missing. Nothing is silently dropped.
    """
    if df.empty:
        return df.copy(), df.copy()
    mask = pd.Series(True, index=df.index)
    reasons = pd.Series("", index=df.index, dtype=object)
    if TARGET_BINARY in df.columns:
        bad_label = ~df[TARGET_BINARY].isin([0, 1, 0.0, 1.0])
        # Allow NaN label only if multiclass present? Fail closed: quarantine NaN label rows
        bad_label = bad_label | df[TARGET_BINARY].isna()
        mask &= ~bad_label
        reasons.loc[bad_label] = "invalid_or_missing_binary_label"
    present_features = [c for c in MODEL_FEATURES if c in df.columns]
    if present_features:
        all_missing = df[present_features].isna().all(axis=1)
        mask &= ~all_missing
        reasons.loc[all_missing] = "all_model_features_missing"
    valid = df[mask].copy()
    quarantined = df[~mask].copy()
    if not quarantined.empty:
        quarantined["quarantine_reason"] = reasons[~mask].values
    return valid, quarantined
