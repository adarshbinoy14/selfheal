from types import SimpleNamespace as NS

from selfheal_agent.executor import MAX_PODS, restart_pod


def pod(name, ready):
    condition = NS(type="Ready", status="True" if ready else "False")
    return NS(metadata=NS(name=name), status=NS(conditions=[condition]))


class FakeCore:
    def __init__(self, pods, fail=False):
        self.pods = pods
        self.fail = fail
        self.deleted = []
        self.selector = None

    def list_namespaced_pod(self, namespace, label_selector, **kwargs):
        self.selector = label_selector
        return NS(items=self.pods)

    def delete_namespaced_pod(self, name, namespace, **kwargs):
        if self.fail:
            raise RuntimeError("boom")
        self.deleted.append(name)


def test_deletes_only_one_broken_pod():
    core = FakeCore([pod("ok", True), pod("bad1", False), pod("bad2", False)])
    assert restart_pod(core).status == "done"
    assert core.deleted == ["bad1"]
    assert core.selector.startswith("app=")


def test_nothing_to_do_when_all_ready():
    core = FakeCore([pod("ok", True)])
    assert restart_pod(core).status == "nothing_to_do"
    assert core.deleted == []


def test_refuses_too_many_pods():
    core = FakeCore([pod(f"p{i}", False) for i in range(MAX_PODS + 1)])
    assert restart_pod(core).status == "refused"
    assert core.deleted == []


def test_refuses_other_namespace():
    core = FakeCore([pod("bad", False)])
    assert restart_pod(core, namespace="kube-system").status == "refused"
    assert core.deleted == []


def test_api_failure_becomes_error():
    core = FakeCore([pod("bad", False)], fail=True)
    assert restart_pod(core).status == "error"
