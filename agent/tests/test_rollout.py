from selfheal_agent.decide import SCALE_DEPLOYMENT
from selfheal_agent.executor import execute, rollout_restart
from selfheal_agent.reader import APP


class FakeApps:
    def __init__(self, fail=False):
        self.fail = fail
        self.patched = []

    def patch_namespaced_deployment(self, name, namespace, body, **kwargs):
        if self.fail:
            raise RuntimeError("boom")
        self.patched.append((name, namespace, body))


def test_patches_only_the_app():
    apps = FakeApps()
    assert rollout_restart(apps).status == "done"
    name, namespace, body = apps.patched[0]
    assert (name, namespace) == (APP, "selfheal")
    assert body["spec"]["template"]["metadata"]["annotations"]


def test_refuses_other_namespace():
    apps = FakeApps()
    assert rollout_restart(apps, "kube-system").status == "refused"
    assert apps.patched == []


def test_api_failure_becomes_error():
    assert rollout_restart(FakeApps(fail=True)).status == "error"


def test_unbuilt_action():
    assert execute(SCALE_DEPLOYMENT).status == "not_implemented"
