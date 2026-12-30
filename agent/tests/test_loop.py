import json
from dataclasses import dataclass, field
from datetime import UTC, datetime

from selfheal_agent import recovery
from selfheal_agent.decide import (
    DELETE_NAMESPACE,
    RESTART_POD,
    ROLLOUT_RESTART,
    decide,
)
from selfheal_agent.executor import ActionResult
from selfheal_agent.logic import Incident, PodState
from selfheal_agent.loop import handle_incident
from selfheal_agent.provider import FakeProvider


@dataclass
class FakeEvidence:
    phase: str = "Running"
    conditions: dict = field(default_factory=dict)
    restart_count: int = 0
    last_terminated_reason: str | None = None
    error_rate: float | None = None
    request_rate: float | None = None
    warning_events: list = field(default_factory=list)
    log_lines: list = field(default_factory=list)


def reply(action):
    data = {"cause": "c", "confidence": "high", "action": action, "reason": "r"}
    return json.dumps(data)


def run(text, approve=True, status="done", seconds=10.0):
    calls = {"execute": [], "recover": [], "written": []}

    def execute(action):
        calls["execute"].append(action)
        return ActionResult(action, status, "fake")

    def recover(pod):
        calls["recover"].append(pod)
        return seconds

    incident = Incident("selfheal", "old-pod", "pod_not_ready", datetime.now(UTC), {})
    record = handle_incident(
        incident,
        collect=FakeEvidence,
        provider=FakeProvider(text),
        decide=decide,
        ask_approval=lambda diagnosis, decision: approve,
        execute=execute,
        recover=recover,
        write_record=calls["written"].append,
        model="fake",
    )
    assert calls["written"] == [record]
    return record, calls


def test_allow_executes_and_recovers():
    record, calls = run(reply(RESTART_POD))
    assert calls["execute"] == [RESTART_POD]
    assert calls["recover"] == ["old-pod"]
    assert record["recovery"] == {"recovered": True, "seconds": 10.0}


def test_approval_yes_executes():
    _, calls = run(reply(ROLLOUT_RESTART), approve=True)
    assert calls["execute"] == [ROLLOUT_RESTART]


def test_approval_no_does_not_execute():
    record, calls = run(reply(ROLLOUT_RESTART), approve=False)
    assert calls["execute"] == []
    assert record["approval"] == {"asked": True, "approved": False}


def test_deny_never_executes():
    record, calls = run(reply(DELETE_NAMESPACE), approve=True)
    assert calls["execute"] == []
    assert record["decision"]["outcome"] == "deny"


def test_invalid_diagnosis_takes_no_action():
    record, calls = run("not json")
    assert calls["execute"] == []
    assert record["error"] == "InvalidReply"


def test_executor_error_is_recorded():
    record, calls = run(reply(RESTART_POD), status="error")
    assert record["execution"]["status"] == "error"
    assert calls["recover"] == []


def test_recovery_timeout_is_not_recovered():
    record, _ = run(reply(RESTART_POD), seconds=None)
    assert record["recovery"]["recovered"] is False


def test_recovery_waits_for_old_pod_to_go(monkeypatch):
    reads = [["old-pod", "new-pod"], ["new-pod"]]
    sleeps = []

    def fake_read(core, discovery):
        return [PodState(name, True, 0) for name in reads.pop(0)], [True]

    monkeypatch.setattr(recovery, "read_state", fake_read)
    recovery.wait_for_recovery(
        None, None, gone="old-pod", sleep=sleeps.append, clock=lambda: 0.0
    )
    assert sleeps == [5.0]
