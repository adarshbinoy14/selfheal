import json

import pytest

from selfheal_agent.diagnosis import (
    ACTIONS,
    CONFIDENCES,
    InvalidReply,
    parse_diagnosis,
)
from selfheal_agent.provider import FakeProvider

GOOD = {
    "cause": "probe failing",
    "confidence": CONFIDENCES[0],
    "action": ACTIONS[0],
    "reason": "health is 503",
}


def parse(text):
    return parse_diagnosis(FakeProvider(text).complete("system", "user"))


@pytest.mark.parametrize("action", ACTIONS)
def test_accepts_each_catalogue_action(action):
    assert parse(json.dumps(GOOD | {"action": action})).action == action


def test_strips_code_fences():
    assert parse(f"```json\n{json.dumps(GOOD)}\n```").cause == GOOD["cause"]


@pytest.mark.parametrize("key", list(GOOD))
def test_rejects_missing_key(key):
    data = {k: v for k, v in GOOD.items() if k != key}
    with pytest.raises(InvalidReply):
        parse(json.dumps(data))


@pytest.mark.parametrize(
    "change",
    [
        {"action": "format_disk"},
        {"confidence": "certain"},
        {"cause": 5},
        {"namespace": "kube-system"},
    ],
)
def test_rejects_bad_value(change):
    with pytest.raises(InvalidReply):
        parse(json.dumps(GOOD | change))


@pytest.mark.parametrize("text", ["not json", "[1, 2]", ""])
def test_rejects_non_object(text):
    with pytest.raises(InvalidReply):
        parse(text)
