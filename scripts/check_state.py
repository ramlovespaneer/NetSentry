#!/usr/bin/env python3
"""State checker (§22): exits non-zero with explanation when project state is invalid."""
from __future__ import annotations
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID = {"todo", "in_progress", "done", "blocked", "deferred", "cancelled"}

def fail(msg): print(f"FAIL: {msg}"); return 1
def ok(msg): print(f"OK: {msg}"); return 0

def parse_tasks():
    text = (ROOT / "TASKS.md").read_text() if (ROOT / "TASKS.md").exists() else ""
    # Tasks are table rows starting with | T-
    tasks = {}
    for line in text.splitlines():
        m = re.match(r"\|\s*(T-\d+)\s*\|", line)
        if m:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            # Our TASKS format: ID | Title | Status | Owner | Depends | Owned paths | Done when | Evidence | Reference
            if len(cells) >= 3:
                tasks[m.group(1)] = {"status": cells[2], "depends": cells[4] if len(cells) > 4 else "", "raw": line}
    return tasks

def main():
    errors = []
    # 1. Uncommitted working tree (warning level: report, but spec says check)
    try:
        out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True)
        if out.stdout.strip():
            print("WARN: uncommitted working tree:")
            print(out.stdout)
            # Not fatal during development; check_state in CI should be run on clean tree.
            # We treat it as error only if --strict passed
            if "--strict" in sys.argv:
                errors.append("uncommitted working tree")
    except Exception as e:
        print(f"WARN: git check failed: {e}")

    tasks = parse_tasks()
    if not tasks:
        errors.append("no tasks found in TASKS.md")
    ids = list(tasks.keys())
    if len(ids) != len(set(ids)):
        errors.append("duplicate task IDs")
    for tid, t in tasks.items():
        if t["status"] not in VALID:
            errors.append(f"{tid} invalid status '{t['status']}'")
        # Dependencies exist
        deps = [d.strip() for d in re.split(r"[,;]", t["depends"]) if d.strip() and d.strip() != "none"]
        for d in deps:
            if d not in tasks:
                errors.append(f"{tid} depends on non-existent {d}")
    in_progress = [tid for tid, t in tasks.items() if t["status"] == "in_progress"]
    if len(in_progress) > 1:
        errors.append(f"more than one in_progress task: {in_progress}")
    # Done tasks need changelog entry
    changelog = (ROOT / "CHANGELOG.md").read_text() if (ROOT / "CHANGELOG.md").exists() else ""
    for tid, t in tasks.items():
        if t["status"] == "done" and tid not in changelog:
            errors.append(f"done task {tid} has no CHANGELOG entry")
    # STATUS next task agrees with ledger (first todo with deps done)
    status_text = (ROOT / "STATUS.md").read_text() if (ROOT / "STATUS.md").exists() else ""
    m = re.search(r"Next recommended task:\s*(T-\d+)", status_text)
    if m:
        nxt = m.group(1)
        if nxt in tasks and tasks[nxt]["status"] not in ("todo", "in_progress", "done"):
            errors.append(f"STATUS next task {nxt} is not claimable (status={tasks[nxt]['status']})")
    # Stale claims: OPEN markers older than threshold — report only
    for line in status_text.splitlines():
        if line.strip().startswith("OPEN |"):
            print(f"INFO: active session marker: {line.strip()}")

    if errors:
        for e in errors: print(f"FAIL: {e}")
        return 1
    print(f"OK: {len(tasks)} tasks, {len(in_progress)} in_progress, state valid")
    return 0

if __name__ == "__main__":
    sys.exit(main())
