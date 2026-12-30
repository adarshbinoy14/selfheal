"""Audit log: one JSON line for each remediation attempt."""

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

AUDIT_PATH = Path(__file__).resolve().parent.parent / "audit" / "audit.jsonl"


def audit_record(
    now: datetime,
    incident,
    evidence,
    diagnosis,
    decision,
    asked: bool,
    approved: bool,
    result,
    recovery_seconds: float | None,
    model: str,
    error: str | None = None,
) -> dict:
    """Build one audit record. No logs, keys or typed input."""
    record = {
        "timestamp": now.isoformat(),
        "incident": {"pod": incident.pod, "reason": incident.reason},
        "evidence": None
        if evidence is None
        else {
            "phase": evidence.phase,
            "conditions": evidence.conditions,
            "restart_count": evidence.restart_count,
            "last_terminated_reason": evidence.last_terminated_reason,
            "error_rate": evidence.error_rate,
            "request_rate": evidence.request_rate,
            "warning_event_count": len(evidence.warning_events),
        },
        "diagnosis": None if diagnosis is None else asdict(diagnosis),
        "decision": None
        if decision is None
        else {"outcome": decision.outcome.value, "reason": decision.reason},
        "approval": {"asked": asked, "approved": approved},
        "execution": None if result is None else asdict(result),
        "recovery": {
            "recovered": recovery_seconds is not None,
            "seconds": recovery_seconds,
        },
        "model": model,
    }
    if error is not None:
        record["error"] = error
    return record

    write_record(record)


def write_record(record: dict, path: Path = AUDIT_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
