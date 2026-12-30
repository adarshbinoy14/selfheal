from selfheal_agent import recovery
from selfheal_agent.logic import PodState

BROKEN = ([PodState("app-1", False, 0)], [])
HEALTHY = ([PodState("app-2", True, 0)], [True])


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


def run(monkeypatch, states):
    def fake_read_state(core, discovery):
        return states.pop(0) if len(states) > 1 else states[0]

    monkeypatch.setattr(recovery, "read_state", fake_read_state)
    fake = FakeClock()
    return recovery.wait_for_recovery(None, None, sleep=fake.sleep, clock=fake.clock)


def test_recovers_after_two_waits(monkeypatch):
    assert run(monkeypatch, [BROKEN, BROKEN, HEALTHY]) == 10.0


def test_times_out(monkeypatch):
    assert run(monkeypatch, [BROKEN]) is None


def test_recovered_at_first_check(monkeypatch):
    assert run(monkeypatch, [HEALTHY]) == 0.0
