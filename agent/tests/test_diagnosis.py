from dataclasses import asdict

from selfheal_agent.diagnosis import ACTIONS, Diagnosis


def test_ACTIONS():
    assert ACTIONS == (
        "restart_pod",
        "rollout_restart",
        "scale_deployment",
        "delete_namespace",
        "no_action",
    )


def test_Diagnosis():
    action = Diagnosis(
        cause="pod_not_ready",
        confidence="High",
        action="restart_pod",
        reason="Overload",
    )
    assert set(asdict(action)) == {"cause", "confidence", "action", "reason"}
