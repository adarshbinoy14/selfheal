"""Remediation executor: the only code that changes the cluster."""

from dataclasses import dataclass

from selfheal_agent.guard import ALLOWED_NAMESPACE, GuardError, check_namespace
from selfheal_agent.reader import APP, connect

MAX_PODS = 3


@dataclass(frozen=True)
class ActionResult:
    action: str
    status: str  # done, nothing_to_do, refused, not_implemented, error
    detail: str


def is_ready(pod) -> bool:
    """Return True only if this pod's Ready condition is "True"."""
    for condition in pod.status.conditions or []:
        if condition.type == "Ready":
            return condition.status == "True"
    return False


def restart_pod(core=None, namespace: str = ALLOWED_NAMESPACE) -> ActionResult:
    """Delete at most one not ready app pod."""

    def result(status, detail):
        return ActionResult("restart_pod", status, detail)

    try:
        check_namespace(namespace)
        if core is None:
            core, _ = connect()
        pods = core.list_namespaced_pod(
            namespace, label_selector=f"app={APP}", _request_timeout=5
        ).items

        # LIMIT 1: more than MAX_PODS pods, refuse
        if len(pods) > MAX_PODS:
            return result("refused", f"too many pods: {len(pods)} > {MAX_PODS}")

        # LIMIT 2: keep only the not ready pods in a list called broken
        broken = [pod for pod in pods if not is_ready(pod)]

        # LIMIT 3: if no broken pods, nothing to do
        if not broken:
            return result("nothing_to_do", "all pods are ready")

        name = broken[0].metadata.name
        core.delete_namespaced_pod(name, namespace, _request_timeout=5)
        return result("done", f"deleted pod {name}")

    except GuardError as exc:
        return result("refused", str(exc))
    except Exception as exc:
        return result("error", type(exc).__name__)
