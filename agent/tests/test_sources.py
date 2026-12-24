from datetime import UTC, datetime
from types import SimpleNamespace as NS

from selfheal_agent.sources import latest_warnings, shape_rates


def fake_event(minute, kind="Warning"):
    return NS(
        type=kind,
        reason="Unhealthy",
        message=f"m{minute}",
        series=None,
        last_timestamp=None,
        event_time=datetime(2026, 12, 24, 12, minute, tzinfo=UTC),
        first_timestamp=None,
    )


def test_sorts_before_slicing():
    events = [fake_event(m) for m in reversed(range(12))]
    events.append(fake_event(30, "Normal"))
    result = latest_warnings(events)
    assert len(result) == 10
    assert result[0].endswith("m2")
    assert result[-1].endswith("m11")


def test_empty_prometheus_result():
    assert shape_rates({"data": {"result": []}})["request_rate"] == 0
