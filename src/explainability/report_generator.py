"""Human-readable explanation report (§10)."""
from __future__ import annotations

def render_explanation(prediction, attack_proba, explanation_dict: dict) -> str:
    if explanation_dict.get("explanation") == "explanation unavailable":
        return f"Prediction: {prediction} (attack probability {attack_proba}). Explanation unavailable: {explanation_dict.get('reason','unknown')}."
    top = explanation_dict.get("top_features", [])
    main = top[0] if top else {}
    return (f"Predicted {prediction} with attack probability {attack_proba:.3f}. "
            f"Main contributing feature: {main.get('feature','none')} ({main.get('direction','')}). "
            f"{explanation_dict.get('explanation','')}. "
            "Note: SHAP explains model behaviour; it does not prove the cause of malicious activity.")
