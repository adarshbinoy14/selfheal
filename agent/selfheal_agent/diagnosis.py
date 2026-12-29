import json
from dataclasses import dataclass

ACTIONS = (
    "restart_pod",
    "rollout_restart",
    "scale_deployment",
    "delete_namespace",
    "no_action",
)

CONFIDENCES = ("low", "medium", "high")


class InvalidReply(ValueError):
    """The model reply cannot be trusted:)"""


@dataclass
class Diagnosis:
    cause: str
    confidence: str
    action: str
    reason: str


def parse_diagnosis(reply: str) -> Diagnosis:
    text = reply.strip()

    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1])
    try:
        data = json.loads(text)
    except json.JSONDecodeError as err:
        raise InvalidReply("Invalid JSON") from err

    if not isinstance(data, dict):
        raise InvalidReply("Not a dictionary")

    if "namespace" in data:
        raise InvalidReply("namespace is not allowed")

    for key in ("cause", "confidence", "action", "reason"):
        if not isinstance(data.get(key), str):
            raise InvalidReply(f"bad or missing {key}")

    if data["action"] not in ACTIONS:
        raise InvalidReply("unknown action")

    if data["confidence"] not in CONFIDENCES:
        raise InvalidReply("unknown confidence")

    return Diagnosis(
        cause=data["cause"],
        confidence=data["confidence"],
        action=data["action"],
        reason=data["reason"],
    )
