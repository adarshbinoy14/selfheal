"""The self healing loop."""

import argparse
import json
import sys
import time
from datetime import UTC, datetime

from selfheal_agent.approval import ask_approval
from selfheal_agent.audit import audit_record, write_record
from selfheal_agent.collector import collect
from selfheal_agent.decide import Outcome, authorize, decide
from selfheal_agent.diagnosis import ACTIONS, parse_diagnosis
from selfheal_agent.executor import execute
from selfheal_agent.logic import evaluate
from selfheal_agent.prompt import SYSTEM_PROMPT, build_user_message
from selfheal_agent.provider import FakeProvider, GroqProvider
from selfheal_agent.reader import connect, read_state
from selfheal_agent.recovery import wait_for_recovery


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


def simulated_reply(action, confidence):
    data = {
        "cause": "SIMULATED",
        "confidence": confidence,
        "action": action,
        "reason": "SIMULATED reply, no model was called",
    }
    return json.dumps(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--simulate", choices=ACTIONS)
    parser.add_argument("--confidence", choices=("low", "high"), default="high")
    args = parser.parse_args()

    core, discovery = connect()
    real = None if args.simulate else GroqProvider()
    model = "simulated" if args.simulate else real.model
    label = "SIMULATED" if args.simulate else model
    print(f"watching, model: {label}", flush=True)

    handled = False
    while True:
        try:
            pods, ready = read_state(core, discovery)
        except Exception as e:
            print(f"read failed: {type(e).__name__}", file=sys.stderr)
        else:
            incident = evaluate(pods, ready, datetime.now(UTC))
            if incident is None:
                handled = False
            elif not handled:
                print(f"incident: {incident.reason} ({label})", flush=True)
                provider = real or FakeProvider(
                    simulated_reply(args.simulate, args.confidence)
                )
                record = handle_incident(
                    incident,
                    collect=collect,
                    provider=provider,
                    decide=decide,
                    ask_approval=ask_approval,
                    execute=execute,
                    recover=lambda pod: wait_for_recovery(core, discovery, gone=pod),
                    write_record=write_record,
                    model=model,
                )
                print(json.dumps(record, indent=2), flush=True)
                handled = True
                if args.once:
                    return
        time.sleep(5)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("stopped")
