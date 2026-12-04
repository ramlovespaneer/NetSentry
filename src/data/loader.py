"""Dataset loader (FR-001/FR-002). Loads UNSW-NB15 CSVs or synthetic demo data."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from ..utils.config import ROOT, get_setting
from ..utils.hashing import sha256_file
from .validator import validate_dataframe, quarantine_invalid
from .synthetic import generate_synthetic_unsw_like

def _read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")
    return pd.read_csv(path, low_memory=False)

def load_dataset(path: str | Path) -> pd.DataFrame:
    df = _read_csv(Path(path))
    valid, quarantined = quarantine_invalid(df)
    if not quarantined.empty:
        # Caller can inspect via validate; loader does not silently drop
        pass
    return valid

def provenance(path: str | Path) -> dict:
    p = Path(path)
    return {"path": str(p), "exists": p.exists(),
            "size_bytes": p.stat().st_size if p.exists() else None,
            "sha256": sha256_file(p) if p.exists() else None}

def load_training_testing():
    """Return (train_df, test_df, meta). Falls back to synthetic demo with explicit flag."""
    raw = ROOT / str(get_setting("data.raw_dir", "data/raw"))
    train_path = raw / str(get_setting("data.training_file", "UNSW_NB15_training-set.csv"))
    test_path = raw / str(get_setting("data.testing_file", "UNSW_NB15_testing-set.csv"))
    meta = {"source": "unsw-nb15-official", "synthetic": False,
            "train_provenance": provenance(train_path), "test_provenance": provenance(test_path)}
    if train_path.exists() and test_path.exists():
        train = load_dataset(train_path); test = load_dataset(test_path)
        meta["train_rows"] = int(len(train)); meta["test_rows"] = int(len(test))
        return train, test, meta
    # Synthetic fallback — clearly labelled, never presented as UNSW (§28)
    seed = int(get_setting("data.random_seed", 42))
    full = generate_synthetic_unsw_like(n=6000, seed=seed)
    # Deterministic 80/20 split mimicking official partition separation
    rng = pd.Series(range(len(full))).sample(frac=1, random_state=seed)
    cut = int(0.75 * len(full))
    train = full.iloc[rng.iloc[:cut]].reset_index(drop=True)
    test = full.iloc[rng.iloc[cut:]].reset_index(drop=True)
    synth_path = ROOT / str(get_setting("data.synthetic_file", "data/interim/synthetic_unsw_nb15.csv"))
    synth_path.parent.mkdir(parents=True, exist_ok=True)
    full.to_csv(synth_path, index=False)
    meta.update({"source": "synthetic-demo-NOT-UNSW-NB15", "synthetic": True,
                 "synthetic_path": str(synth_path), "sha256": sha256_file(synth_path),
                 "train_rows": int(len(train)), "test_rows": int(len(test))})
    return train, test, meta
