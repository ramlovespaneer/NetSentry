"""Structured-ish logging with sanitisation (§17: strip secrets from logs)."""
from __future__ import annotations
import logging, re, sys
from pathlib import Path

_SECRET_RE = re.compile(r"(api[_-]?key|password|secret|token)\s*[:=]\s*\S+", re.I)

def sanitise(text: str) -> str:
    return _SECRET_RE.sub(r"\1=[REDACTED]", str(text))

class SanitisingFilter(logging.Filter):
    def filter(self, record):
        try:
            record.msg = sanitise(record.getMessage())
            record.args = ()
        except Exception:
            pass
        return True

def get_logger(name: str = "netsentry", level: str = "INFO", log_dir: str | Path | None = None) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    sh = logging.StreamHandler(sys.stdout); sh.setFormatter(fmt); sh.addFilter(SanitisingFilter())
    logger.addHandler(sh)
    if log_dir:
        p = Path(log_dir); p.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(p / "netsentry.log"); fh.setFormatter(fmt); fh.addFilter(SanitisingFilter())
        logger.addHandler(fh)
    logger.propagate = False
    return logger
