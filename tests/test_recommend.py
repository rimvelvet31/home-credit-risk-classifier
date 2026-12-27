from credit_risk.recommend import recommend


def test_low_risk_is_approved():
    assert recommend(0.05) == "Approve"


def test_high_risk_is_rejected():
    assert recommend(0.28) == "Reject"


def test_risk_at_the_cutoff_is_rejected():
    assert recommend(0.14) == "Reject"
