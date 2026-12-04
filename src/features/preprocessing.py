"""Preprocessing pipeline (§7.2): impute -> encode -> scale. Fit on train only."""
from __future__ import annotations
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from .schema import NUMERICAL_FEATURES, CATEGORICAL_FEATURES, MODEL_FEATURES

def build_preprocessor(scaled: bool = True, min_frequency=None) -> Pipeline:
    """Return a fitted-ready ColumnTransformer+Pipeline.

    Numerical: median imputation (never zero-fill by default, §7.2).
    Categorical: most-frequent imputation + one-hot with handle_unknown='infrequent_if_exist'
    when min_frequency set, else 'ignore' — unseen categories degrade gracefully.
    Scaling: StandardScaler only for scale-sensitive models (LR, LOF).
    """
    numeric_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scaled:
        numeric_steps.append(("scaler", StandardScaler()))
    numeric_pipe = Pipeline(numeric_steps)
    if min_frequency:
        ohe = OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=min_frequency, sparse_output=False)
    else:
        ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    categorical_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("ohe", ohe),
    ])
    pre = ColumnTransformer([
        ("num", numeric_pipe, NUMERICAL_FEATURES),
        ("cat", categorical_pipe, CATEGORICAL_FEATURES),
    ])
    return pre

def ensure_feature_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Add missing model features as NaN so pipeline rejects/ imputes explicitly, preserve order."""
    out = df.copy()
    for col in MODEL_FEATURES:
        if col not in out.columns:
            out[col] = pd.NA
    return out[MODEL_FEATURES]

def get_feature_names(preprocessor) -> list[str]:
    try:
        return list(preprocessor.get_feature_names_out())
    except Exception:
        return []
