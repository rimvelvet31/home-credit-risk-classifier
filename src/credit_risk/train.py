from pathlib import Path

import duckdb
import joblib
import mlflow
from sklearn.dummy import DummyClassifier
from sklearn.metrics import brier_score_loss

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

    mlflow.set_tracking_uri("sqlite:///mlflow.db")  # where the notebook is stored
    mlflow.set_experiment("credit-risk")  # which folder to use

    with mlflow.start_run(run_name="placeholder"):  # start one attempt
        model = train(table)
        risk = model.predict_proba(table[FEATURES])[:, 1]
        brier = brier_score_loss(table["TARGET"], risk)

        mlflow.log_param("model", "DummyClassifier")
        mlflow.log_param("rows", len(table))
        mlflow.log_metric("brier_score", brier)

    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/model.joblib")

    print(f"Trained on {len(table)} applicants")
    print(f"Risk for everyone: {risk[0]:.1%}")
    print(f"Brier score: {brier:.3f}")
