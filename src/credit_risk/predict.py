from functools import cache
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

from credit_risk.features import FEATURES
from credit_risk.recommend import recommend

app = FastAPI(title="Credit risk API")


class Applicant(BaseModel):
    income: float
    loan_amount: float
    loan_payment: float
    age_years: float
    years_employed: float | None = None
    active_loans: int = 0
    past_refusals: int = 0
    avg_days_late: float | None = None


class Prediction(BaseModel):
    risk: float = Field(ge=0, le=1)
    recommendation: Literal["Approve", "Reject"]


@cache
def load_model():
    """Read the model file once, then reuse it."""
    return joblib.load("models/model.joblib")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(applicant: Applicant) -> Prediction:
    row = pd.DataFrame([applicant.model_dump()], columns=FEATURES, dtype=float)
    risk = float(load_model().predict_proba(row)[0, 1])
    return Prediction(risk=risk, recommendation=recommend(risk))
