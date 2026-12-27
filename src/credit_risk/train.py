from pathlib import Path

import duckdb
import joblib
from sklearn.dummy import DummyClassifier

FEATURES = [
    "income",
    "loan_amount",
    "loan_payment",
    "age_years",
    "years_employed",
    "active_loans",
    "past_refusals",
    "avg_days_late",
]


def train(table):
    """Fit a placeholder model that gives everyone the same risk."""
    model = DummyClassifier(strategy="prior")
    model.fit(table[FEATURES], table["TARGET"])
    return model


if __name__ == "__main__":
    table = duckdb.sql("SELECT * FROM 'data/processed/features.parquet'").df()
    model = train(table)

    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/model.joblib")

    risk = model.predict_proba(table[FEATURES])[:, 1]
    print(f"Trained on {len(table)} applicants")
    print(f"Risk for everyone: {risk[0]:.1%}")
