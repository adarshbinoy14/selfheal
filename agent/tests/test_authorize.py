import pytest

from selfheal_agent.decide import Decision, Outcome, authorize


@pytest.mark.parametrize(
    "outcome, approved, expected",
    [
        (Outcome.ALLOW, False, True),
        (Outcome.ALLOW, True, True),
        (Outcome.NEEDS_APPROVAL, False, False),
        (Outcome.NEEDS_APPROVAL, True, True),
        (Outcome.DENY, False, False),
        (Outcome.DENY, True, False),
    ],
)
def test_authorize(outcome, approved, expected):
    assert authorize(Decision(outcome, "test"), approved) is expected
