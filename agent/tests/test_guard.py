import pytest

from selfheal_agent.guard import GuardError, check_context, check_namespace


def test_allowed_context():
    check_context("k3d-selfheal")


def test_refused_context():
    with pytest.raises(GuardError):
        check_context("prod")


def test_allowed_namespace():
    assert check_namespace("selfheal") == "selfheal"


@pytest.mark.parametrize("namespace", ["kube-system", "monitoring", ""])
def test_refused_namespace(namespace):
    with pytest.raises(GuardError):
        check_namespace(namespace)
