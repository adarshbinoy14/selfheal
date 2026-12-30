from dataclasses import dataclass
from enum import Enum

from selfheal_agent.diagnosis import ACTIONS, CONFIDENCES, Diagnosis

RESTART_POD, ROLLOUT_RESTART, SCALE_DEPLOYMENT, DELETE_NAMESPACE, NO_ACTION = ACTIONS

LOW, MEDIUM, HIGH = CONFIDENCES


class Outcome(Enum):
    ALLOW = "allow"
    NEEDS_APPROVAL = "needs_approval"
    DENY = "deny"


@dataclass(frozen=True)
class Decision:
    outcome: Outcome
    reason: str


RISK_TABLE = {
    RESTART_POD: Outcome.ALLOW,
    ROLLOUT_RESTART: Outcome.NEEDS_APPROVAL,
    SCALE_DEPLOYMENT: Outcome.NEEDS_APPROVAL,
    DELETE_NAMESPACE: Outcome.DENY,
    NO_ACTION: Outcome.ALLOW,
}


def decide(diagnosis: Diagnosis) -> Decision:
    outcome = RISK_TABLE.get(diagnosis.action, Outcome.DENY)
    if diagnosis.confidence == LOW and outcome == Outcome.ALLOW:
        outcome = Outcome.NEEDS_APPROVAL
    reason = f"{diagnosis.action} is {outcome.value}"
    return Decision(outcome, reason)


def authorize(decision: Decision, approved: bool) -> bool:
    if decision.outcome == Outcome.ALLOW:
        return True
    elif decision.outcome == Outcome.NEEDS_APPROVAL:
        return approved
    elif decision.outcome == Outcome.DENY:
        return False
    else:
        return False
