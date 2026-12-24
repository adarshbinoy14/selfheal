from types import SimpleNamespace as NS

import pytest

from selfheal_agent.guard import GuardError
from selfheal_agent.reader import read_pod_status, shape_pod


def fake_pod(terminated=None, restarts=0):
    status = NS(
        phase="Running",
        conditions=[NS(type="Ready", status="False")],
        container_statuses=[
            NS(restart_count=restarts, last_state=NS(terminated=terminated))
        ],
    )
    return NS(metadata=NS(name="app-1"), status=status)


def test_never_crashed():
    assert shape_pod(fake_pod()) == {
        "pod": "app-1",
        "phase": "Running",
        "conditions": {"Ready": "False"},
        "restart_count": 0,
        "last_terminated_reason": None,
    }


def test_crashed_before():
    result = shape_pod(fake_pod(NS(reason="OOMKilled"), restarts=2))
    assert result["restart_count"] == 2
    assert result["last_terminated_reason"] == "OOMKilled"


def test_pending_pod_has_no_lists():
    pod = fake_pod()
    pod.status.conditions = None
    pod.status.container_statuses = None
    assert shape_pod(pod)["conditions"] == {}


def test_no_pods():
    core = NS(list_namespaced_pod=lambda *a, **k: NS(items=[]))
    assert read_pod_status(core)["phase"] == "Missing"


def test_refused_namespace():
    with pytest.raises(GuardError):
        read_pod_status(None, "kube-system")
