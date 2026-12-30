from selfheal_agent.diagnosis import ACTIONS
from selfheal_agent.prompt import ACTION_DESCRIPTIONS, SYSTEM_PROMPT


def test_every_action_is_described():
    for name in ACTIONS:
        assert ACTION_DESCRIPTIONS[name]
        assert f"{name}: {ACTION_DESCRIPTIONS[name]}" in SYSTEM_PROMPT
