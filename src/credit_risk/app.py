import os

import requests
import streamlit as st
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2.id_token import fetch_id_token

API_URL = os.getenv("API_URL", "http://localhost:8000")


def get_headers():
    """On Cloud Run the API is private, so send a Google identity token."""
    if not API_URL.startswith("https://"):
        return {}
    token = fetch_id_token(Request(), API_URL)
    return {"Authorization": f"Bearer {token}"}


st.title("Loan review")

with st.form("applicant"):
    income = st.number_input("Income", min_value=1.0, value=28000.0)
    loan_amount = st.number_input("Loan amount", min_value=1.0, value=50000.0)
    loan_payment = st.number_input("Loan payment", min_value=1.0, value=5000.0)
    age_years = st.number_input("Age", min_value=18.0, value=22.0)
    years_employed = st.number_input(
        "Years employed", min_value=0.0, value=None, help="Leave empty if not employed"
    )
    active_loans = st.number_input("Active loans at other lenders", min_value=0)
    past_refusals = st.number_input("Past refusals", min_value=0)
    avg_days_late = st.number_input(
        "Average days late",
        min_value=0.0,
        value=None,
        help="Leave empty if there are no past payments",
    )

    submitted = st.form_submit_button("Check risk", type="primary")

if submitted:
    applicant = {
        "income": income,
        "loan_amount": loan_amount,
        "loan_payment": loan_payment,
        "age_years": age_years,
        "years_employed": years_employed,
        "active_loans": active_loans,
        "past_refusals": past_refusals,
        "avg_days_late": avg_days_late,
    }

    try:
        response = requests.post(
            f"{API_URL}/predict", json=applicant, headers=get_headers(), timeout=10
        )
        response.raise_for_status()
    except (requests.RequestException, GoogleAuthError):
        st.error("The risk service is not available. Try again.")
        st.stop()

    result = response.json()
    st.metric("Risk", f"{result['risk']:.0%}")
    st.write(result["recommendation"])
