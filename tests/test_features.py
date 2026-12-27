from credit_risk.features import build_features


def test_features_match_the_hand_worked_table():
    features = build_features("sample_data")

    rows = features.select(
        "SK_ID_CURR, active_loans, past_refusals, avg_days_late"
    ).fetchall()

    assert rows == [
        (1, 0, 0, 0),  # Ana: always on time
        (2, 1, 2, 6),  # Ben: 12 days late, then on time
        (3, 0, 0, 0),  # Carla: early counts as 0
        (4, 2, 0, 2.5),  # Dan: 5 days late, then on time
        (5, 0, 0, None),  # Ella: no history
        (6, 0, 0, None),  # Finn: no history
    ]
