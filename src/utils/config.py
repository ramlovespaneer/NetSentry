"""Centralised configuration loader (§3.2, §4.3)."""
from __future__ import annotations
import os
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "config"

def _load_yaml(name: str) -> dict:
    path = CONFIG_DIR / name
    if not path.exists():
        return {}
    if yaml is None:
        raise RuntimeError("PyYAML required to load config; install pyyaml")
    return yaml.safe_load(path.read_text()) or {}

def load_settings() -> dict:
    return _load_yaml("settings.yaml")

def load_thresholds() -> dict:
    return _load_yaml("thresholds.yaml")

def load_schema_versions() -> dict:
    return _load_yaml("schema_versions.yaml")

def get_setting(key_path: str, default=None):
    """Dot-path lookup, e.g. get_setting('app.host'). Env override NETSENTRY_* wins."""
    env_key = "NETSENTRY_" + key_path.upper().replace(".", "_")
    if env_key in os.environ:
        return os.environ[env_key]
    data = load_settings()
    cur = data
    for part in key_path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur

def db_path() -> Path:
    return ROOT / str(get_setting("database.path", "netsentry.db"))

def models_dir() -> Path:
    p = ROOT / str(get_setting("models.dir", "models"))
    p.mkdir(parents=True, exist_ok=True)
    return p
