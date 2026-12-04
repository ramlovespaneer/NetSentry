"""Split strategy (§7.3): official test untouched; train -> train/val stratified, seeded, persisted."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from ..features.schema import TARGET_MULTICLASS

def row_hash(series) -> str:
    return hashlib.sha256(",".join(map(str, series)).encode()).hexdigest()

def duplicate_overlap(df_a: pd.DataFrame, df_b: pd.DataFrame, cols=None) -> dict:
    cols = cols or list(df_a.columns)
    ha = {row_hash(r) for _, r in df_a[cols].iterrows()}
    hb = {row_hash(r) for _, r in df_b[cols].iterrows()}
    overlap = ha & hb
    return {"a_rows": len(ha), "b_rows": len(hb), "overlap": len(overlap),
            "overlap_pct_of_smaller": round(100 * len(overlap) / max(1, min(len(ha), len(hb))), 3)}

def split_train_val(train_df: pd.DataFrame, val_size: float = 0.2, seed: int = 42, persist_path: str | Path | None = None):
    """Stratify on attack_cat (multiclass task). Rare classes: if a class has <2 members, stratify falls back."""
    stratify = None
    if TARGET_MULTICLASS in train_df.columns:
        counts = train_df[TARGET_MULTICLASS].value_counts()
        if (counts >= 2).all():
            stratify = train_df[TARGET_MULTICLASS]
    tr, va = train_test_split(train_df, test_size=val_size, random_state=seed, stratify=stratify)
    tr = tr.reset_index(drop=True); va = va.reset_index(drop=True)
    if persist_path:
        p = Path(persist_path); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"seed": seed, "val_size": val_size,
                                 "train_ids": tr["id"].tolist() if "id" in tr.columns else list(range(len(tr))),
                                 "val_ids": va["id"].tolist() if "id" in va.columns else list(range(len(va)))}, indent=2))
    return tr, va
