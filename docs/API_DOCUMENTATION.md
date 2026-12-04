# API Documentation (§13)
Base: http://127.0.0.1:8000 (localhost bind by default). Errors: {error:{code,message,details}} with HTTP status.
- GET / — health
- POST /predict — single prediction {flow:{...}} -> decision + dedup/alert_id; 422 rejected if schema invalid
- POST /predict/batch — {flows:[...]} max 1000
- POST /explain — explanation generation
- GET /alerts?limit= — list alerts
- GET /alerts/{id} — details (404 documented error)
- PATCH /alerts/{id} — {review_status, outcome, investigator_notes}; validates lifecycle/outcome values
- GET /statistics — monitoring statistics
- GET /models/status — model status
Validation: missing features, wrong types, unsupported schemas, oversized requests (1 MiB default) rejected, never repaired in API layer. State-changing endpoints require NETSENTRY_API_KEY env var when configured.
