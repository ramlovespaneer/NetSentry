"""SHAP explainer (§10): TreeExplainer for trees, aggregation of one-hot back to original columns."""
from __future__ import annotations
import numpy as np
import pandas as pd

def aggregate_one_hot(feature_names: list[str], contributions: np.ndarray) -> dict:
    """Aggregate proto_* etc. back to proto (§10 design rules)."""
    agg: dict[str, float] = {}
    for name, val in zip(feature_names, contributions):
        # ColumnTransformer prefixes: cat__proto_tcp -> proto (collapse one-hot),
        # num__dur -> num__dur (keep full numeric name, readable and unambiguous)
        if name.startswith("cat__"):
            base = name.split("__", 1)[1].split("_", 1)[0]
        else:
            base = name
        agg[base] = agg.get(base, 0.0) + float(val)
    return agg

def explain_prediction(bundle: dict, df_row: pd.DataFrame, predicted_class_idx: int | None = None) -> dict:
    """Return local explanation or {'explanation': 'unavailable', 'reason': ...} (§10)."""
    try:
        import shap
    except ImportError:
        return {"explanation": "explanation unavailable", "reason": "shap_not_installed"}
    try:
        from ..features.preprocessing import ensure_feature_columns
        X = bundle["preprocessor"].transform(ensure_feature_columns(df_row))
        feature_names = list(bundle["preprocessor"].get_feature_names_out())
        model = bundle["model"]
        # TreeExplainer for tree models; fallback to Explainer generic
        try:
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(X)
        except Exception:
            explainer = shap.Explainer(model, X)
            shap_values = explainer(X).values
        shap_values = np.asarray(shap_values)
        # Handle multiclass: shap_values shape (n, features, classes) or list per class
        if shap_values.ndim == 3:
            idx = predicted_class_idx or 0
            contrib = shap_values[0, :, idx]
        elif isinstance(shap_values, list):
            idx = predicted_class_idx or 0
            contrib = np.asarray(shap_values[idx])[0]
        else:
            contrib = shap_values[0]
        agg = aggregate_one_hot(feature_names, contrib)
        top = sorted(agg.items(), key=lambda kv: abs(kv[1]), reverse=True)[:5]
        summary_parts = []
        for feat, val in top:
            direction = "raised" if val > 0 else "lowered"
            summary_parts.append(f"{feat} {direction} the attack score ({val:+.3f})")
        return {"explanation": "; ".join(summary_parts) or "no contributions",
                "top_features": [{"feature": f, "contribution": round(float(v), 4),
                                  "direction": "raised" if v > 0 else "lowered"} for f, v in top],
                "explainer": "shap", "background": "training_sample"}
    except Exception as e:
        return {"explanation": "explanation unavailable", "reason": str(e)}

def global_importance(bundle: dict, X_sample) -> dict:
    try:
        import shap
        explainer = shap.TreeExplainer(bundle["model"])
        vals = explainer.shap_values(X_sample)
        vals = np.asarray(vals)
        if vals.ndim == 3:
            vals = np.abs(vals).mean(axis=(0, 2))
        elif isinstance(vals, list):
            vals = np.mean([np.abs(v).mean(axis=0) for v in vals], axis=0)
        else:
            vals = np.abs(vals).mean(axis=0)
        names = list(bundle["preprocessor"].get_feature_names_out())
        agg = aggregate_one_hot(names, vals)
        return {"global_importance": sorted(agg.items(), key=lambda kv: kv[1], reverse=True)[:10]}
    except Exception as e:
        return {"explanation": "explanation unavailable", "reason": str(e)}
