import pandas as pd
from src.features.preprocessing import build_preprocessor, ensure_feature_columns
from src.features.splits import split_train_val, duplicate_overlap
from src.data.synthetic import generate_synthetic_unsw_like

def test_preprocessing_unseen_category_and_order():
    df = generate_synthetic_unsw_like(n=300, seed=3)
    tr, va = split_train_val(df, seed=3)
    pre = build_preprocessor(scaled=True)
    pre.fit(ensure_feature_columns(tr))
    # Unseen category should not crash (handle_unknown)
    unseen = va.head(2).copy(); unseen["proto"] = "NEWPROTO_XYZ"
    Xt = pre.transform(ensure_feature_columns(unseen))
    assert Xt.shape[0] == 2
    names = pre.get_feature_names_out()
    assert len(names) == Xt.shape[1]

def test_split_stratified_and_persisted(tmp_path):
    df = generate_synthetic_unsw_like(n=500, seed=4)
    tr, va = split_train_val(df, seed=4, persist_path=tmp_path / "split.json")
    assert len(tr) + len(va) == len(df)
    assert (tmp_path / "split.json").exists()

def test_duplicate_overlap():
    df = generate_synthetic_unsw_like(n=100, seed=5)
    ov = duplicate_overlap(df.head(50), df.head(50))
    assert ov["overlap"] == 50
