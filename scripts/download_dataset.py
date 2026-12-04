#!/usr/bin/env python3
"""Download UNSW-NB15 files into data/raw/ and record provenance (§6.1).

Manual step: the official site may require form/registration. This script
prints the official URLs and, if files are already present, records SHA-256.
It never fabricates checksums.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.utils.hashing import sha256_file
from src.utils.config import ROOT

URLS = {
    "UNSW_NB15_training-set.csv": "https://research.unsw.edu.au/projects/unsw-nb15-dataset",
    "UNSW_NB15_testing-set.csv": "https://research.unsw.edu.au/projects/unsw-nb15-dataset",
    "UNSW-NB15_features.csv": "https://research.unsw.edu.au/projects/unsw-nb15-dataset",
}

def main():
    raw = ROOT / "data/raw"; raw.mkdir(parents=True, exist_ok=True)
    print("Official source:", URLS["UNSW_NB15_training-set.csv"])
    print("Place the three CSVs in data/raw/ (never modify them). Reference rows: train 175,341 / test 82,332 (§6.1) — verify actual files.")
    for name in URLS:
        p = raw / name
        if p.exists():
            print(f"{name}: {p.stat().st_size} bytes sha256={sha256_file(p)}")
        else:
            print(f"{name}: NOT PRESENT — download from official UNSW page and place in data/raw/")

if __name__ == "__main__":
    main()
