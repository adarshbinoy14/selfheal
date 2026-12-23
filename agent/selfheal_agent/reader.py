"""Read pods and EndpointSlices. All cluster input lives here."""

from kubernetes import client, config

from selfheal_agent.guard import ALLOWED_NAMESPACE, check_context, check_namespace
from selfheal_agent.logic import PodState

APP = "selfheal-app"


def connect():
    _, active = config.list_kube_config_contexts()
    check_context(active["name"])
    config.load_kube_config(context=active["name"])
    return client.CoreV1Api(), client.DiscoveryV1Api()


def read_state(core, discovery, namespace: str = ALLOWED_NAMESPACE):
    check_namespace(namespace)
    pod_list = core.list_namespaced_pod(
        namespace, label_selector=f"app={APP}", _request_timeout=5
    )
    slice_list = discovery.list_namespaced_endpoint_slice(
        namespace,
        label_selector=f"kubernetes.io/service-name={APP}",
        _request_timeout=5,
    )

    pods = []
    for pod in pod_list.items:
        statuses = pod.status.container_statuses or []
        ready = bool(statuses) and all(s.ready for s in statuses)
        restarts = sum(s.restart_count for s in statuses)
        pods.append(PodState(pod.metadata.name, ready, restarts))

    endpoints_ready = []
    for item in slice_list.items:
        for endpoint in item.endpoints or []:
            endpoints_ready.append(endpoint.conditions.ready is not False)

    return pods, endpoints_ready
