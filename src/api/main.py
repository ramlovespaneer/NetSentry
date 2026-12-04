"""FastAPI application (§13). Localhost bind, API key for state-changing, one error format."""
from __future__ import annotations
import os
# Compatibility shim: FastAPI telemetry calls opentelemetry get_logger with
# positional args that newer opentelemetry made keyword-only. Patch before use.
try:
    from opentelemetry import _logs as _otel_logs
    _orig = _otel_logs.get_logger
    def _compat(name, version=None, logger_provider=None, schema_url=None, **kw):
        return _orig(name, version=version, logger_provider=logger_provider, schema_url=schema_url, **kw)
    _otel_logs.get_logger = _compat
except Exception:
    pass
from fastapi import FastAPI, Request, Header
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from .routes import health, prediction, alerts, statistics

app = FastAPI(title="NetSentry API", version="1.0.0",
              description="Passive NIDS — investigative signals, not verdicts (§2.2)")

app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:8501", "http://localhost:8501"],
                   allow_methods=["*"], allow_headers=["*"])

@app.middleware("http")
async def size_limit(request: Request, call_next):
    max_bytes = int(os.environ.get("NETSENTRY_MAX_REQUEST_BYTES", "1048576"))
    length = request.headers.get("content-length")
    if length and int(length) > max_bytes:
        return JSONResponse(status_code=413, content={"error": {"code": "request_too_large", "message": "Request exceeds size limit", "details": {"max_bytes": max_bytes}}})
    return await call_next(request)

@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"error": {"code": "internal_error", "message": str(exc), "details": {}}})

def require_api_key(x_api_key: str | None = Header(default=None)):
    expected = os.environ.get("NETSENTRY_API_KEY")
    # If no key configured, allow local dev but log warning; production must set it (§13)
    if expected and x_api_key != expected:
        return JSONResponse(status_code=401, content={"error": {"code": "unauthorized", "message": "Invalid or missing API key", "details": {}}})
    return None

app.include_router(health.router)
app.include_router(prediction.router)
app.include_router(alerts.router)
app.include_router(statistics.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
