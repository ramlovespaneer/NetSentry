# NetSentry — Agent Contract

> Copied from Master Specification v3.0 §28–29 (T-000 bootstrap). This file is
> changed only by a human-approved task (§22). Source of truth for scope/design
> remains the Master Specification; changing it requires a version bump and a
> CHANGELOG entry.

## Safe implementation rules (§28)

- Preserve changes made by others. Never revert, overwrite or discard work you did not make.
- Avoid destructive Git commands (`reset --hard`, `clean -fd`, force-push, branch deletion) unless a human explicitly approves them.
- Treat raw datasets, raw captures and raw evidence as immutable or append-only.
- Use explicit UTC dates (ISO 8601) and record sources. Record SHA-256 hashes of datasets, captures and model artifacts.
- Never invent metrics, results, sources or claims about standards. Never report an unexecuted experiment as completed.
- Keep evidence states separate in alerts, documents and reports: **observed** (measured in data or logs), **predicted** (model output), **inferred**, **hypothesised** and **recommended**. Never present a prediction as an observation.
- Fail closed. When inputs are invalid or evidence is incomplete, return `inconclusive` or `rejected` rather than guess.
- Use only authorised network data. Never commit credentials or private captures.

## Agent contract (§29)

**Authority.** This specification is the source of truth. Do not silently change scope, architecture, feature definitions or priorities. If a technical conflict arises, explain it, record it under *Open decisions* in STATUS.md and propose the smallest justified correction.

**Inspect before changing.** Inspect the repository structure, read the relevant documents and related modules, identify existing functionality and dependencies, and decide whether the change affects other components. Never overwrite existing work without understanding it.

**Implementation discipline.** One task at a time. Do not build future features early, add unnecessary dependencies or abstraction, or present placeholder functionality as complete. Keep modules independently testable, follow existing naming and preserve existing interfaces unless a change is justified.

**Machine-learning discipline.** Never train on, tune against or select with the official test partition. Never fit preprocessing on test data. Never resample before splitting. Never treat fields from different sources as equivalent without verifying their semantics. Never invent metrics or report unexecuted experiments. Keep model and preprocessing compatible. Record seeds and configurations.

**Security discipline.** No automatic blocking. No testing on unauthorised networks. No exposure of private captures. No committed credentials. No loading of untrusted model artifacts. No payload storage without a documented requirement. Do not suppress security-related errors.

**Testing discipline.** Every functional change has tests. Run the relevant unit and integration tests, report the actual outcomes, explain failures, and claim success only after verification.

**Documentation discipline.** Update documentation when a module is added, an interface changes, a dependency is added, a feature schema changes, a model changes, a design decision is made or a limitation is found.

**Reporting.** End every session with the handoff report from §26 (see STATUS.md).

## Start-of-session procedure (§23)

1. Read AGENTS.md. 2. Read STATUS.md. 3. Read TASKS.md. 4. Read latest CHANGELOG.md entry.
5. Inspect Git (branch, status, log). 6. Run `scripts/check_state.py`. 7. Check active-session markers.
8. Review unfinished tasks. 9. Search for existing work (§27).
Do not implement until you can state: current state, what is verified, the single task you will claim, owned paths, and verification to run.
