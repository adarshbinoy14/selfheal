import pytest

from selfheal_agent.guard import GuardError, check_target


def test_allowed_target():
    check_target("k3d-selfheal", "selfheal")


@pytest.mark.parametrize(
    "context, namespace",
    [("prod", "selfheal"), ("k3d-selfheal", "kube-system")],
)
def test_refused_target(context, namespace):
    with pytest.raises(GuardError):
        check_target(context, namespace)
