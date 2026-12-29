"""Read Warning events, app logs and request rates."""

import json
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from kubernetes.client.exceptions import ApiException

from selfheal_agent.guard import ALLOWED_NAMESPACE, check_namespace
from selfheal_agent.reader import APP

QUERY = 'sum by (path, status) (rate(http_requests_total{namespace="selfheal"}[1m]))'
PROXY = (
    "/api/v1/namespaces/monitoring/services/"
    "monitoring-kube-prometheus-prometheus:9090/proxy/api/v1/query"
)


def event_time(event) -> datetime:
    series = getattr(event, "series", None)
    return (
        (series and series.last_observed_time)
        or event.last_timestamp
        or event.event_time
        or event.first_timestamp
        or event.metadata.creation_timestamp
        or datetime.min.replace(tzinfo=UTC)
    )


def drop_stale(events, now: datetime) -> list:
    """Keep events seen in the last 15 minutes."""
    return [e for e in events if now - event_time(e) <= timedelta(minutes=15)]


def latest_warnings(events) -> list[str]:
    """Keep Warning events, sort by time, return the last 10 oldest first."""
    warnings = sorted((e for e in events if e.type == "Warning"), key=event_time)
    return [
        f"{event_time(e).isoformat()} {e.reason}: {e.message}" for e in warnings[-10:]
    ]


def read_events(core, namespace: str = ALLOWED_NAMESPACE) -> list[str]:
    check_namespace(namespace)
    events = core.list_namespaced_event(namespace, _request_timeout=5).items
    ours = [e for e in events if (e.involved_object.name or "").startswith(APP)]
    return latest_warnings(drop_stale(ours, datetime.now(UTC)))


def read_logs(core, pod: str, namespace: str = ALLOWED_NAMESPACE) -> list[str]:
    # Logs stay local and are never sent to the LLM in v0.2 (no redaction yet).
    check_namespace(namespace)
    if not pod:
        return []
    try:
        response = core.read_namespaced_pod_log(
            pod,
            namespace,
            tail_lines=50,
            _preload_content=False,
            _request_timeout=5,
        )
    except ApiException as error:
        # 404: pod not found. 400: container not started.
        if error.status in (400, 404):
            return []
        raise
    return response.data.decode(errors="replace").splitlines()


def shape_rates(body: dict) -> dict:
    rates = [
        {
            "path": item["metric"].get("path", ""),
            "status": item["metric"].get("status", ""),
            "rate": round(float(item["value"][1]), 3),
        }
        for item in body["data"]["result"]
    ]
    errors = sum(r["rate"] for r in rates if r["status"].startswith("5"))
    return {
        "error_rate": round(errors, 3),
        "request_rate": round(sum(r["rate"] for r in rates), 3),
        "request_rates": rates,
    }


def read_rates() -> dict:
    """Ask Prometheus through the API server proxy. None means unknown."""
    command = [
        "kubectl",
        "--context",
        "k3d-selfheal",
        "get",
        "--raw",
        f"{PROXY}?{urlencode({'query': QUERY})}",
    ]
    try:
        done = subprocess.run(
            command, capture_output=True, text=True, check=True, timeout=15
        )
        return shape_rates(json.loads(done.stdout))
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as error:
        print(f"prometheus read failed: {error}", file=sys.stderr)
        return {"error_rate": None, "request_rate": None, "request_rates": []}
