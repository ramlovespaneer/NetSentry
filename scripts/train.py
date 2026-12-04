#!/usr/bin/env python3
"""Train all candidates, select on validation, evaluate selected once on test (§8.4).

Usage: python scripts/train.py
Writes: models/*.joblib + *.json, reports/experiments/*.json, docs/MODEL_EXPERIMENTS.md summary.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.loader import load_training_testing
from src.features.splits import split_train_val, duplicate_overlap
from src.models.train import run_all_experiments, train_candidate, save_artifact
from src.models.evaluate import binary_metrics, multiclass_metrics
from src.models.predict import predict_with_bundle
from src.utils.config import ROOT
import pandas as pd

def main():
    train_df, test_df, meta = load_training_testing()
    print(f"Data source: {meta['source']} (synthetic={meta['synthetic']}) train={len(train_df)} test={len(test_df)}")
    print(f"Train provenance: {meta.get('train_provenance')}")
    tr, va = split_train_val(train_df, val_size=0.2, seed=42, persist_path=ROOT / "reports/experiments/split_indices.json")
    print(f"Split: train={len(tr)} val={len(va)}")
    print(f"Duplicate overlap train/val: {duplicate_overlap(tr, va)}")
    print(f"Duplicate overlap train/test: {duplicate_overlap(tr, test_df)}")
    results = run_all_experiments(tr, va, seed=42)
    # Selection rationale from validation (written BEFORE test evaluation, §8.4)
    def best(task):
        cands = [r for r in results if r.get("task") == task and "validation_metrics" in r]
        if task == "binary":
            return max(cands, key=lambda r: r["validation_metrics"].get("f1", 0))
        return max(cands, key=lambda r: r["validation_metrics"].get("macro_f1", 0))
    sel_bin = best("binary"); sel_multi = best("multiclass")
    print(f"Selected binary (validation F1): {sel_bin['model']} {sel_bin['validation_metrics']}")
    print(f"Selected multiclass (validation macro-F1): {sel_multi['model']} {sel_multi['validation_metrics']}")
    # Evaluate selected ONCE on untouched test partition
    from src.models.predict import load_artifact, find_artifact
    from src.utils.config import models_dir
    test_results = {}
    for task, sel, target in [("binary", sel_bin, "label"), ("multiclass", sel_multi, "attack_cat")]:
        path, expected = find_artifact(models_dir(), task, sel["model"])
        bundle = load_artifact(path, expected)
        pred, proba, _ = predict_with_bundle(bundle, test_df)
        if task == "binary":
            score = proba[:, 1] if proba is not None else None
            test_results[task] = binary_metrics(test_df[target], pred, score)
        else:
            test_results[task] = multiclass_metrics(test_df[target], pred, proba)
        print(f"Test ({task}, {sel['model']}): {test_results[task]}")
    report = {"data_meta": meta, "selection": {"binary": sel_bin, "multiclass": sel_multi},
              "test_metrics": test_results, "all_validation": results}
    out = ROOT / "reports/experiments/model_comparison.json"
    out.write_text(json.dumps(report, indent=2, default=str))
    # Human summary
    md = ROOT / "reports/experiments/model_comparison.md"
    md.write_text(f"""# Model comparison (executed run)

Data source: **{meta['source']}** (synthetic={meta['synthetic']}) — {'SYNTHETIC DEMO, not UNSW-NB15' if meta['synthetic'] else 'Official UNSW-NB15'}
Train rows: {len(train_df)} · Test rows: {len(test_df)} · Seed: 42

## Selection rationale (validation only, before test)
- Binary selected: **{sel_bin['model']}** validation F1={sel_bin['validation_metrics'].get('f1')}
- Multiclass selected: **{sel_multi['model']}** validation macro-F1={sel_multi['validation_metrics'].get('macro_f1')}

## Test metrics (selected models, evaluated once)
- Binary: {json.dumps(test_results['binary'], default=str)}
- Multiclass: {json.dumps(test_results['multiclass'], default=str)}

## All validation candidates
{json.dumps(results, indent=2, default=str)}
""")
    print(f"Wrote {out} and {md}")

if __name__ == "__main__":
    main()
