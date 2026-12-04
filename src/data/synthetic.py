"""Deterministic synthetic UNSW-NB15-like generator for offline demo/tests.

IMPORTANT: This is NOT UNSW-NB15 data. It exists so the pipeline, API and
dashboard can be demonstrated and tested without downloading the real dataset
(which cannot be fetched in every sandbox). Every artifact trained on it is
labelled 'synthetic-demo' in metadata and reports. When real CSVs are placed
in data/raw/, scripts/train.py trains on the real data instead.
Evidence state: synthetic = hypothesised distribution, not observed traffic.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from ..features.schema import ATTACK_CATEGORIES

_PROTOS = ["tcp", "udp", "icmp"]
_SERVICES = ["-", "ftp", "http", "ssh", "smtp", "dns", "ftp-data", "pop3", "telnet"]
_STATES = ["FIN", "CON", "RST", "INT", "REJ", "S0", "S1", "S2", "S3"]
_SFLAGS = ["S", "SF", "SA", "SR", "RA", "R", "F", "FR"]
_DFLAGS = ["S", "SF", "SA", "SR", "RA", "R", "F", "FR"]

def generate_synthetic_unsw_like(n: int = 6000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    # ~55% normal, rest split across 9 attacks (Worms/Shellcode rarest, §8.5)
    cats = (["Normal"] * 55 + ["Analysis"] * 4 + ["Backdoor"] * 4 + ["DoS"] * 8 +
            ["Exploits"] * 9 + ["Fuzzers"] * 5 + ["Generic"] * 8 +
            ["Reconnaissance"] * 4 + ["Shellcode"] * 1 + ["Worms"] * 2)
    attack_cat = rng.choice(cats, size=n)
    label = (attack_cat != "Normal").astype(int)
    is_attack = label == 1

    def num(base, attack_shift, scale=1.0):
        vals = rng.gamma(shape=2.0, scale=base, size=n) * scale
        vals = np.where(is_attack, vals * attack_shift, vals)
        return np.round(vals, 3)

    df = pd.DataFrame({
        "id": np.arange(1, n + 1),
        "dur": num(0.5, 1.8),
        "proto": rng.choice(_PROTOS, size=n, p=[0.7, 0.25, 0.05]),
        "service": rng.choice(_SERVICES, size=n),
        "state": rng.choice(_STATES, size=n),
        "spkts": num(5, 3.0), "dpkts": num(4, 2.5),
        "sbytes": num(500, 4.0), "dbytes": num(400, 3.0),
        "rate": num(20, 5.0), "sttl": rng.integers(60, 256, size=n),
        "dttl": rng.integers(60, 256, size=n),
        "sload": num(1000, 4.0), "dload": num(800, 3.0),
        "sloss": num(0.1, 5.0), "dloss": num(0.1, 5.0),
        "sinpkt": num(10, 2.0), "dinpkt": num(10, 2.0),
        "sres": rng.integers(0, 100, size=n), "dres": rng.integers(0, 100, size=n),
        "sdata": num(3, 2.0), "ddata": num(3, 2.0),
        "swin": rng.integers(0, 1000, size=n), "dwin": rng.integers(0, 1000, size=n),
        "stcpb": num(100, 2.0), "dtcpb": num(100, 2.0),
        "sflags": rng.choice(_SFLAGS, size=n), "dflags": rng.choice(_DFLAGS, size=n),
        "s_ecne": rng.integers(0, 2, size=n), "d_ecne": rng.integers(0, 2, size=n),
        "s_cne": rng.integers(0, 2, size=n), "d_cne": rng.integers(0, 2, size=n),
        "s_ce": rng.integers(0, 2, size=n), "d_ce": rng.integers(0, 2, size=n),
        "s_lcne": rng.integers(0, 2, size=n), "d_lcne": rng.integers(0, 2, size=n),
        "s_tcne": rng.integers(0, 2, size=n), "d_tcne": rng.integers(0, 2, size=n),
        "s_syn": rng.integers(0, 5, size=n), "d_syn": rng.integers(0, 5, size=n),
        "s_fin": rng.integers(0, 5, size=n), "d_fin": rng.integers(0, 5, size=n),
        "s_urg": rng.integers(0, 3, size=n), "d_urg": rng.integers(0, 3, size=n),
        "s_ctr": rng.integers(0, 10, size=n), "d_ctr": rng.integers(0, 10, size=n),
        "ct_srv_src": num(5, 3.0), "ct_srv_dst": num(5, 3.0),
        "ct_dst_ltm": num(5, 3.0), "ct_src_ltm": num(5, 3.0),
        "ct_dst_sport_ltm": num(3, 2.0), "ct_dst_src_ltm": num(3, 2.0),
        "label": label, "attack_cat": attack_cat,
    })
    # Inject a small amount of missingness (documented, not zero-filled)
    for col in ["service", "sbytes", "rate"]:
        idx = rng.choice(n, size=int(0.01 * n), replace=False)
        df.loc[idx, col] = np.nan
    return df
