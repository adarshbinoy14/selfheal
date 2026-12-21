"""Poll the cluster and print one JSON line when the state changes."""

import json
import sys
import time
from dataclasses import asdict
from datetime import UTC, datetime

from selfheal_agent.logic import evaluate
from selfheal_agent.reader import connect, read_state

INTERVAL_SECONDS = 5


def main():
    core, discovery = connect()
    state = None
    while True:
        try:
            pods, endpoints_ready = read_state(core, discovery)
        except Exception as error:
            print(f"read failed: {error}", file=sys.stderr)
        else:
            now = datetime.now(UTC)
            incident = evaluate(pods, endpoints_ready, now)
            new_state = "incident" if incident else "healthy"
            if new_state != state:
                event = new_state
                if state == "incident":
                    event = "recovered"
                line = {"event": event, "at": now}
                if incident:
                    line["incident"] = asdict(incident)
                print(json.dumps(line, default=str), flush=True)
                state = new_state
        time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("stopped")
