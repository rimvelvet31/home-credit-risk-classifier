import pytest
from fastapi.testclient import TestClient

from credit_risk import predict
from credit_risk.features import build_features
from credit_risk.train import train

ELLA = {"income": 28000, "loan_amount": 50000, "loan_payment": 5000, "age_years": 22}


@pytest.fixture
def client(monkeypatch):
    model = train(build_features("sample_data").df())
    monkeypatch.setattr(predict, "load_model", lambda: model)
    return TestClient(predict.app)


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_predict_works_without_any_history(client):
    result = client.post("/predict", json=ELLA).json()

    assert result["risk"] == pytest.approx(2 / 6)
    assert result["recommendation"] == "Reject"


def test_missing_income_is_refused(client):
    no_income = {"loan_amount": 50000, "loan_payment": 5000, "age_years": 22}

    assert client.post("/predict", json=no_income).status_code == 422
