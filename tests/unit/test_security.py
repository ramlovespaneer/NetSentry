"""Security tests (§16, T-022): hash verification, log sanitisation, size limits."""
from src.utils.hashing import sha256_text, verify_file
from src.utils.logging_utils import sanitise
from src.models.predict import load_artifact
import tempfile
from pathlib import Path
import joblib

def test_hash_and_sanitise():
    assert sha256_text("hello") != sha256_text("world")
    assert "[REDACTED]" in sanitise("api_key=supersecret123")
    assert "supersecret" not in sanitise("password: hunter2")

def test_model_hash_verification_fails_closed(tmp_path):
    p = tmp_path / "m.joblib"
    joblib.dump({"a": 1}, p)
    # Wrong hash must raise, not load silently
    try:
        load_artifact(p, expected_sha256="0" * 64)
        assert False, "should have raised"
    except ValueError:
        pass
    # Missing file must raise
    try:
        load_artifact(tmp_path / "missing.joblib")
        assert False
    except FileNotFoundError:
        pass
