"""Refuse to run anywhere except the local selfheal cluster."""

ALLOWED_CONTEXT = "k3d-selfheal"
ALLOWED_NAMESPACE = "selfheal"


class GuardError(RuntimeError):
    pass


def check_context(context: str) -> None:
    """Raise GuardError unless context is the allowed one."""
    if context != ALLOWED_CONTEXT:
        raise GuardError(f"refusing to run in context {context!r}")


def check_namespace(namespace: str) -> str:
    """Return namespace if allowed, otherwise raise GuardError."""
    if namespace != ALLOWED_NAMESPACE:
        raise GuardError(f"refusing to touch namespace {namespace!r}")
    return namespace
