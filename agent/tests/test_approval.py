import pytest

from selfheal_agent.approval import ask_approval
from selfheal_agent.decide import HIGH, ROLLOUT_RESTART, decide
from selfheal_agent.diagnosis import Diagnosis

DIAGNOSIS = Diagnosis("cause", HIGH, ROLLOUT_RESTART, "reason")


@pytest.mark.parametrize(
    "typed, expected",
    [("yes", True), ("no", False), ("", False), ("YES ", False), ("yes ", False)],
)
def test_only_exact_yes_approves(typed, expected):
    result = ask_approval(
        DIAGNOSIS,
        decide(DIAGNOSIS),
        input_fn=lambda prompt: typed,
        is_interactive=lambda: True,
    )
    assert result is expected


def test_non_interactive_does_not_ask():
    def fail_if_asked(prompt):
        raise AssertionError("should not ask")

    result = ask_approval(
        DIAGNOSIS,
        decide(DIAGNOSIS),
        input_fn=fail_if_asked,
        is_interactive=lambda: False,
    )
    assert result is False
