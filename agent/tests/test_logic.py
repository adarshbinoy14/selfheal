from datetime import UTC, datetime

from selfheal_agent.logic import PodState, evaluate

NOW = datetime(2026, 12, 21, tzinfo=UTC)
GOOD = PodState(name="app-1", ready=True, restarts=0)
BAD = PodState(name="app-1", ready=False, restarts=0)


def test_healthy():
    assert evaluate([GOOD], [True], NOW) is None


def test_pod_not_ready():
    assert evaluate([BAD], [False], NOW).reason == "pod_not_ready"


def test_no_ready_endpoints():
    assert evaluate([GOOD], [], NOW).reason == "no_ready_endpoints"


def test_pod_missing():
    assert evaluate([], [], NOW).reason == "pod_missing"


def test_ready_pod_with_no_ready_endpoints():
    """A ready pod whose only endpoint is not ready is still an incident."""
    assert evaluate([GOOD], [False], NOW).reason == "no_ready_endpoints"
