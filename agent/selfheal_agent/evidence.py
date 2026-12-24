from dataclasses import dataclass


@dataclass
class Evidence:
    pod: str
    phase: str
    conditions: dict
    restart_count: int
    last_terminated_reason: str | None
    warning_events: list
    log_lines: list
    error_rate: float
    request_rate: float
    request_rates: list | None = None


def build_evidence(raw: dict) -> Evidence:
    events = raw["warning_events"][-10:]
    lines = [line[:300] for line in raw["log_lines"][-50:]]
    shaped = {**raw, "warning_events": events, "log_lines": lines}
    return Evidence(**shaped)
