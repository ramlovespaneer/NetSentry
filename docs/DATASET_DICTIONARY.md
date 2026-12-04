# Dataset Dictionary (§6, T-002/T-003)
Source: UNSW-NB15 https://research.unsw.edu.au/projects/unsw-nb15-dataset
Files expected in data/raw/: UNSW_NB15_training-set.csv, UNSW_NB15_testing-set.csv, UNSW-NB15_features.csv
Reference rows (§6.1): training 175,341 / testing 82,332 / total 257,673 — verify actual files with `python scripts/download_dataset.py` (records SHA-256, sizes).
Partitions are NOT random halves; test is a harder generalisation check — report with that limitation.
Targets: label (0 Normal, 1 Attack), attack_cat (Normal + Analysis, Backdoor, DoS, Exploits, Fuzzers, Generic, Reconnaissance, Shellcode, Worms). Inspect spelling/whitespace/missing before training; missing category is never assumed normal.
Features (schema unsw-nb15-v1, src/features/schema.py): 42 numerical + 5 categorical (proto, service, state, sflags, dflags). Key features: dur, proto, service, state, spkts, dpkts, sbytes, dbytes, rate, sttl, dttl, sload, dload, sinpkt, dinpkt, ct_* (window-based connection counts). Excluded from inputs: id, label, attack_cat (leakage/identifier control, §7.1). Every feature is justified in/out in notebooks/01 and docs/DATA_PREPROCESSING.md.
Synthetic demo: when real CSVs are absent, src/data/synthetic.py generates a deterministic UNSW-like dataset labelled synthetic-demo-NOT-UNSW-NB15 in all metadata/reports. Never present synthetic metrics as UNSW results.
