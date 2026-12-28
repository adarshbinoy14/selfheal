from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from selfheal_agent.sources import drop_stale


def aged(minutes, now):
    seen = now - timedelta(minutes=minutes)
    return SimpleNamespace(series=None, last_timestamp=seen)


def test_drop_stale():
    now = datetime(2026, 12, 28, 12, 0, tzinfo=UTC)
    fresh = aged(5, now)
    old = aged(20, now)
    assert drop_stale([fresh, old], now) == [fresh]
