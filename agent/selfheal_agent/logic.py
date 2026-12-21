"""Pure detector logic: plain data in, Incident or None out."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class PodState:
    name: str
    ready: bool
    restarts: int


@dataclass
class Incident:
    namespace: str
    pod: str
    reason: str
    detected_at: datetime
    signals: dict


def evaluate(
    pods: list[PodState], endpoints_ready: list[bool], now: datetime
) -> Incident | None:
    signals = {"ready_endpoints": sum(endpoints_ready)}

    if not pods:
        return Incident("selfheal", "", "pod_missing", now, signals)

    first = pods[0].name

    if not any(pod.ready for pod in pods):
        return Incident("selfheal", first, "pod_not_ready", now, signals)

    if not any(endpoints_ready):
        return Incident("selfheal", first, "no_ready_endpoints", now, signals)

    return None
