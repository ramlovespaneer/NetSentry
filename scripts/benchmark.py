#!/usr/bin/env python3
"""Inference latency benchmark (§3.2: median + p95, targets from measurements)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.loader import load_training_testing
from src.models.predict import load_artifact, find_artifact, predict_with_bundle
from src.models.evaluate import latency_benchmark
from src.utils.config import models_dir

def main():
    _, test_df, _ = load_training_testing()
    sample = test_df.head(100)
    path, expected = find_artifact(models_dir(), "binary", "random_forest")
    if not path.exists():
        print("No model artifact — run scripts/train.py first"); return
    bundle = load_artifact(path, expected)
    result = latency_benchmark(lambda X: predict_with_bundle(bundle, X), sample, n_repeats=5)
    print(result)
    Path("reports/experiments/latency_benchmark.json").write_text(str(result))

if __name__ == "__main__":
    main()
