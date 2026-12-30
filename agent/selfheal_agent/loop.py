"""The self healing loop."""

from datetime import UTC, datetime

from selfheal_agent.audit import audit_record
from selfheal_agent.decide import Outcome, authorize
from selfheal_agent.diagnosis import parse_diagnosis
from selfheal_agent.prompt import SYSTEM_PROMPT, build_user_message


def handle_incident(
    incident,
    *,
    collect,
    provider,
    decide,
    ask_approval,
    execute,
    recover,
    write_record,
    model,
):
    evidence = diagnosis = decision = result = seconds = error = None
    asked = approved = False

    # A. diagnose, fail closed
    try:
        evidence = collect()
        message = build_user_message(evidence)
        reply = provider.complete(
            SYSTEM_PROMPT,
            message,
        )
        diagnosis = parse_diagnosis(reply)
    except Exception as e:
        error = type(e).__name__

    # B. decide, approve, authorize, execute, recover
    if diagnosis:
        decision = decide(diagnosis)
        if decision.outcome == Outcome.NEEDS_APPROVAL:
            asked = True
            approved = ask_approval(diagnosis, decision)
        if authorize(decision, approved):
            result = execute(diagnosis.action)
            if result.status == "done":
                seconds = recover(incident.pod)

    # C. always write the record and return it
    record = audit_record(
        now=datetime.now(UTC),
        incident=incident,
        evidence=evidence,
        diagnosis=diagnosis,
        decision=decision,
        asked=asked,
        approved=approved,
        result=result,
        recovery_seconds=seconds,
        model=model,
        error=error,
    )
    write_record(record)
    return record
