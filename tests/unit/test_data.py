import pandas as pd
from src.data.validator import validate_dataframe, quarantine_invalid
from src.data.synthetic import generate_synthetic_unsw_like

def test_synthetic_shape_and_targets():
    df = generate_synthetic_unsw_like(n=200, seed=1)
    assert "label" in df.columns and "attack_cat" in df.columns
    assert set(df["label"].unique()) <= {0, 1}
    assert "Normal" in df["attack_cat"].values

def test_validate_and_quarantine():
    df = generate_synthetic_unsw_like(n=100, seed=2)
    report = validate_dataframe(df)
    assert report["rows"] == 100
    bad = df.copy()
    bad.loc[0, "label"] = 99
    valid, quarantined = quarantine_invalid(bad)
    assert len(quarantined) == 1
    assert quarantined.iloc[0]["quarantine_reason"] == "invalid_or_missing_binary_label"
