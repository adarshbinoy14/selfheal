from selfheal_agent.evidence import build_evidence

RAW = {
    "pod": "a",
    "phase": "Running",
    "conditions": {"Ready": "False"},
    "restart_count": 3,
    "last_terminated_reason": None,
    "warning_events": [],
    "log_lines": [],
    "error_rate": 0.2,
    "request_rate": 0.2,
}


def test_keeps_newest_10_events():
    data = {**RAW, "warning_events": list(range(15))}
    result = build_evidence(data)
    assert len(result.warning_events) == 10
    assert result.warning_events[0] == 5


def test_keeps_last_50_lines():
    data = {**RAW, "log_lines": ["x"] * 60}
    result = build_evidence(data)
    assert len(result.log_lines) == 50


def test_cuts_long_lines():
    data = {**RAW, "log_lines": ["x" * 500]}
    result = build_evidence(data)
    assert len(result.log_lines[0]) == 300
