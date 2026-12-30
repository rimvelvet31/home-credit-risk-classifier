import sys
from pathlib import Path

import duckdb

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

QUERY = """
-- 1. Active loans at other lenders, one row per person
WITH bureau_summary AS (
    SELECT
        SK_ID_CURR,
        COUNT(*) FILTER (WHERE CREDIT_ACTIVE = 'Active') AS active_loans
    FROM read_csv('{data_dir}/bureau.csv')
    GROUP BY SK_ID_CURR
),

-- 2. Past refusals, one row per person
previous_summary AS (
    SELECT
        SK_ID_CURR,
        COUNT(*) FILTER (WHERE NAME_CONTRACT_STATUS = 'Refused') AS past_refusals
    FROM read_csv('{data_dir}/previous_application.csv')
    GROUP BY SK_ID_CURR
),

-- 3. Average days late, one row per person (early counts as 0)
payment_summary AS (
    SELECT
        SK_ID_CURR,
        AVG(GREATEST(DAYS_ENTRY_PAYMENT - DAYS_INSTALMENT, 0)) AS avg_days_late
    FROM read_csv('{data_dir}/installments_payments.csv')
    WHERE DAYS_ENTRY_PAYMENT IS NOT NULL
    GROUP BY SK_ID_CURR
)

-- 4. Join the summaries to the applicants
SELECT
    app.SK_ID_CURR,
    app.TARGET,
    app.AMT_INCOME_TOTAL AS income,
    app.AMT_CREDIT AS loan_amount,
    app.AMT_ANNUITY AS loan_payment,
    -app.DAYS_BIRTH / 365 AS age_years,
    -NULLIF(app.DAYS_EMPLOYED, 365243) / 365 AS years_employed,
    COALESCE(bureau_summary.active_loans, 0) AS active_loans,
    COALESCE(previous_summary.past_refusals, 0) AS past_refusals,
    payment_summary.avg_days_late
FROM read_csv('{data_dir}/application_train.csv') AS app
LEFT JOIN bureau_summary USING (SK_ID_CURR)
LEFT JOIN previous_summary USING (SK_ID_CURR)
LEFT JOIN payment_summary USING (SK_ID_CURR)
ORDER BY app.SK_ID_CURR
"""


def build_features(data_dir):
    """Turn the four tables into one row per applicant."""
    return duckdb.sql(QUERY.format(data_dir=data_dir))


if __name__ == "__main__":
    features = build_features(sys.argv[1])
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    features.write_parquet("data/processed/features.parquet")
    features.show()
