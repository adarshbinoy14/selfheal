"""Recovery check: poll until the detector sees no incident."""

import time
from datetime import UTC, datetime

from selfheal_agent.logic import evaluate
from selfheal_agent.reader import read_state


def wait_for_recovery(
    core,
    discovery,
    timeout: float = 90.0,
    interval: float = 5.0,
    gone: str | None = None,
    sleep=time.sleep,
    clock=time.monotonic,
) -> float | None:
    """Return seconds until recovered, or None on timeout."""
    start = clock()
    while True:
        try:
            pods, endpoints_ready = read_state(core, discovery)
            incident = evaluate(pods, endpoints_ready, datetime.now(tz=UTC))
            if incident is None and gone not in [p.name for p in pods]:
                return clock() - start
        except Exception:
            pass  # a failed read is not proof of recovery
        if clock() - start >= timeout:
            return None
        sleep(interval)
