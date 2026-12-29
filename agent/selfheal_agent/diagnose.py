"""Collect evidence, ask the model, print the diagnosis. Executes nothing."""

import argparse
import json
import sys
import time
from dataclasses import asdict

from selfheal_agent.collector import collect
from selfheal_agent.diagnosis import InvalidReply, parse_diagnosis
from selfheal_agent.prompt import SYSTEM_PROMPT, build_user_message
from selfheal_agent.provider import FakeProvider, GroqProvider, ProviderError


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fake-reply", help="use this text instead of calling Groq")
    args = parser.parse_args()
    try:
        if args.fake_reply is None:
            provider = GroqProvider()
        else:
            provider = FakeProvider(args.fake_reply)
        message = build_user_message(collect())
        start = time.perf_counter()
        reply = provider.complete(SYSTEM_PROMPT, message)
        print(f"latency: {time.perf_counter() - start:.2f} s", file=sys.stderr)
        diagnosis = parse_diagnosis(reply)
    except (ProviderError, InvalidReply) as err:
        print(f"no diagnosis: {err}", file=sys.stderr)
        return 1
    if diagnosis.action == "delete_namespace":
        print("FLAG: delete_namespace must always be denied", file=sys.stderr)
    print(json.dumps(asdict(diagnosis), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
