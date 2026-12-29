import json
from dataclasses import dataclass

from selfheal_agent.prompt import build_user_message


@dataclass
class FakeEvidence:
    log_lines: list
    error_rate: float | None
    request_rate: float | None
    request_rates: list


def test_logs_left_out():
    message = build_user_message(FakeEvidence(["SECRET"], 0.0, 0.0, []))
    assert "SECRET" not in message


def test_unknown_rates():
    message = build_user_message(FakeEvidence([], None, None, []))
    data = json.loads(message)
    assert data["error_rate"] == "unknown"
    assert data["request_rates"] == "unknown"
