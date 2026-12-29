"""Collect one Evidence snapshot and print it as JSON."""

import json
from dataclasses import asdict

from selfheal_agent.evidence import build_evidence
from selfheal_agent.reader import connect, read_pod_status
from selfheal_agent.sources import read_events, read_logs, read_rates


def collect():
    core, _ = connect()
    status = read_pod_status(core)
    raw = {
        **status,
        "warning_events": read_events(core),
        "log_lines": read_logs(core, status["pod"]),
        **read_rates(),
    }
    return build_evidence(raw)


def main():
    print(json.dumps(asdict(collect()), indent=2))
