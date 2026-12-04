"""Canonical UNSW-NB15 feature schema v1 (§6.3, §7, FR-019).

Verify every definition against the official UNSW-NB15_features.csv when the
real dataset is acquired (T-002); record any mismatch in docs/DATASET_DICTIONARY.md.
"""
from __future__ import annotations

FEATURE_SCHEMA_VERSION = "unsw-nb15-v1"
PREPROCESSING_VERSION = "preproc-v1"

CATEGORICAL_FEATURES = ["proto", "service", "state", "sflags", "dflags"]

NUMERICAL_FEATURES = [
    "dur", "spkts", "dpkts", "sbytes", "dbytes", "rate", "sttl", "dttl",
    "sload", "dload", "sloss", "dloss", "sinpkt", "dinpkt", "sres", "dres",
    "sdata", "ddata", "swin", "dwin", "stcpb", "dtcpb",
    "s_ecne", "d_ecne", "s_cne", "d_cne", "s_ce", "d_ce",
    "s_lcne", "d_lcne", "s_tcne", "d_tcne", "s_syn", "d_syn",
    "s_fin", "d_fin", "s_urg", "d_urg", "s_ctr", "d_ctr",
    "ct_srv_src", "ct_srv_dst", "ct_dst_ltm", "ct_src_ltm",
    "ct_dst_sport_ltm", "ct_dst_src_ltm",
]

MODEL_FEATURES = NUMERICAL_FEATURES + CATEGORICAL_FEATURES  # order preserved for pipeline
# Note: pipeline reorders via ColumnTransformer; MODEL_FEATURES is the input contract.
TARGET_BINARY = "label"
TARGET_MULTICLASS = "attack_cat"
ID_COLUMN = "id"

ATTACK_CATEGORIES = [
    "Normal", "Analysis", "Backdoor", "DoS", "Exploits",
    "Fuzzers", "Generic", "Reconnaissance", "Shellcode", "Worms",
]

# Fields excluded from model inputs (§7.1) — leakage / identifier control
EXCLUDED_FROM_INPUTS = [ID_COLUMN, TARGET_BINARY, TARGET_MULTICLASS]

def validate_feature_columns(columns) -> dict:
    cols = list(columns)
    present = [c for c in MODEL_FEATURES if c in cols]
    missing = [c for c in MODEL_FEATURES if c not in cols]
    extra = [c for c in cols if c not in MODEL_FEATURES and c not in EXCLUDED_FROM_INPUTS]
    return {"present": present, "missing": missing, "extra": extra,
            "compatible": len(missing) == 0}
