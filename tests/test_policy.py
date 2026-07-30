from sentinelpay.models.policy import DecisionPolicy


def test_decision_policy_boundaries() -> None:
    policy = DecisionPolicy()
    assert policy.decide(0.05) == ("low", "approve")
    assert policy.decide(0.20) == ("medium", "step_up_authentication")
    assert policy.decide(0.50) == ("high", "manual_review")
    assert policy.decide(0.90) == ("critical", "decline")
