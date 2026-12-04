"""Threat scoring & severity (§11.1). Score = 100 * P(Attack|X)."""
from __future__ import annotations
from ..utils.config import load_thresholds

def threat_score_from_binary_proba(p_attack: float) -> float:
    return round(max(0.0, min(1.0, float(p_attack))) * 100, 2)

def threat_score_from_multiclass_proba(p_normal: float) -> float:
    return threat_score_from_binary_proba(1.0 - float(p_normal))

def severity_from_score(score: float, thresholds: dict | None = None) -> str:
    bands = (thresholds or load_thresholds()).get("threat_score", {}).get("bands",
             {"low": [0, 29], "moderate": [30, 59], "high": [60, 79], "critical": [80, 100]})
    if score >= bands["critical"][0]: return "Critical"
    if score >= bands["high"][0]: return "High"
    if score >= bands["moderate"][0]: return "Moderate"
    return "Low"
