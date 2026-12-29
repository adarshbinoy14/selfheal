import sys

from selfheal_agent.decide import Decision
from selfheal_agent.diagnosis import Diagnosis


def stdin_is_interactive() -> bool:
    return sys.stdin.isatty()


def ask_approval(
    diagnosis: Diagnosis,
    decision: Decision,
    input_fn=input,
    is_interactive=stdin_is_interactive,
) -> bool:
    # CHECK 1
    if not is_interactive():
        return False

    print(f"Cause:  {diagnosis.cause}")
    print(f"Action: {diagnosis.action} (confidence {diagnosis.confidence})")
    print(f"Why:    {diagnosis.reason}")
    print(f"Guard:  {decision.reason}")
    try:
        answer = input_fn("Type yes to approve: ")
    except EOFError:
        answer = ""

    # CHECK 2
    if answer == "yes":
        return True
    return False
