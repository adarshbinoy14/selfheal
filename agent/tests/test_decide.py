import pytest

from selfheal_agent.decide import (
    DELETE_NAMESPACE,
    HIGH,
    LOW,
    NO_ACTION,
    RESTART_POD,
    ROLLOUT_RESTART,
    SCALE_DEPLOYMENT,
    Outcome,
    decide,
)
from selfheal_agent.diagnosis import Diagnosis


@pytest.mark.parametrize(
    "action, confidence, expected",
    [
        (NO_ACTION, HIGH, Outcome.ALLOW),
        (RESTART_POD, HIGH, Outcome.ALLOW),
        (ROLLOUT_RESTART, HIGH, Outcome.NEEDS_APPROVAL),
        (SCALE_DEPLOYMENT, HIGH, Outcome.NEEDS_APPROVAL),
        (DELETE_NAMESPACE, HIGH, Outcome.DENY),
        (DELETE_NAMESPACE, LOW, Outcome.DENY),
        (RESTART_POD, LOW, Outcome.NEEDS_APPROVAL),
        (NO_ACTION, LOW, Outcome.NEEDS_APPROVAL),
        ("made_up_action", HIGH, Outcome.DENY),
    ],
)
def test_decide(action, confidence, expected):
    diagnosis = Diagnosis("cause", confidence, action, "reason")
    assert decide(diagnosis).outcome == expected
