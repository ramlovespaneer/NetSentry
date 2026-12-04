# Security (§17, T-022)
Passive operation only — no blocking/modification. Authorised traffic only; no payload storage; minimum retention; credentials stripped from logs (src/utils/logging_utils.py sanitisation).
Model security: joblib/pickle can execute code — load only project artifacts, verify SHA-256 before every load (src/models/predict.py load_artifact), fail closed on mismatch/missing.
API: localhost bind, API key for state-changing, input/size validation. DB: parameterised queries, foreign keys.
Limits: outputs are investigative signals, not verdicts; not a SIEM/firewall/EDR replacement. Security tests: tests/unit/test_security.py.
