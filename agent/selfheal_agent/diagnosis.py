from dataclasses import dataclass

ACTIONS = (
    "restart_pod",
    "rollout_restart",
    "scale_deployment",
    "delete_namespace",
    "no_action",
)


@dataclass
class Diagnosis:
    cause: str
    confidence: str
    action: str
    reason: str
