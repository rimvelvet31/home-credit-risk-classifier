# Home Credit Risk Classifier

[![CI](https://github.com/rimvelvet31/home-credit-risk-classifier/actions/workflows/ci.yml/badge.svg)](https://github.com/rimvelvet31/home-credit-risk-classifier/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat&logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?style=flat&logo=uv&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-D7FF64?style=flat&logo=ruff&logoColor=black)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)

> **Work in progress.** The project setup and automatic checks are done. The model, API, and officer app are being built, and this README grows with them.

## Table of contents

1. [Executive summary](#executive-summary)
2. [Problem statement](#problem-statement)
3. [Dataset](#dataset)
4. [Approach](#approach)
5. [Run it locally](#run-it-locally)
6. [Limitations](#limitations)
7. [Next steps](#next-steps)

## Executive summary

Home Credit lends to people with little or no credit history, whom many banks turn away. Its loan officers have to judge who can repay without much to go on. Approving the wrong person loses money, and rejecting the wrong person loses a good customer.

This project gives the officer a second opinion. A model learns from past loans whose repayment is already known, then estimates how likely a new applicant is to struggle with repayment. The officer sees the risk, the main reasons behind it, a recommendation to approve or reject, and an amount the applicant can afford.

The officer always makes the final decision.

## Problem statement

A loan officer needs a decision for each application: approve or reject. This project treats that as a binary classification problem: for each applicant, predict the probability of payment difficulty.

The model may only use what is known when the person applies: the application form, their loans at other lenders, and their history with Home Credit.

### How the prediction is used

| The officer sees | Example (made-up applicant) |
| --- | --- |
| Risk of payment difficulty | 28% |
| Main reasons | Late payments on past loans, high existing debt, short time in current job |
| Recommendation | Reject, because 28% is above the 14% cutoff |
| Affordable amount | Based on loan payments of up to 30% of income, and never more than requested |

### Where the cutoff comes from

The starting cutoff is the risk at which a loan breaks even. If a repaid loan earns 10% of its amount and a failed loan loses 60%, then:

```math
\text{cutoff} = \frac{10}{10 + 60} \approx 14\%
```

Below 14%, the expected profit is larger than the expected loss. The 10%, 60%, and 30% figures are assumptions, not Home Credit's real numbers, and the final cutoff will be set on validation data.

### Success metrics

- **ROC-AUC** measures how well the model ranks risky applicants above safe ones, where 0.5 is a coin flip and 1.0 is perfect.
- **Profit at the cutoff** turns the approve and reject decisions into money, using the assumptions above.

## Dataset

The data comes from the [Home Credit Default Risk](https://www.kaggle.com/competitions/home-credit-default-risk) competition on Kaggle, provided by Home Credit. The main table has 307,511 loan applications, and about 8% of them had payment difficulty.

| File | Contents | Used for |
| --- | --- | --- |
| `application_train.csv` | One row per application, with the `TARGET` column | The target and the applicant's details |
| `bureau.csv` | Past loans at other lenders | First version |
| `previous_application.csv` | Past applications at Home Credit | First version |
| `installments_payments.csv` | Payments made on past Home Credit loans | First version |
| `credit_card_balance.csv` | Monthly balances of past Home Credit cards | Later improvement |
| `POS_CASH_balance.csv` | Monthly balances of past Home Credit point-of-sale and cash loans | Later improvement |
| `bureau_balance.csv` | Monthly status of the loans in `bureau.csv` | Later improvement |
| `application_test.csv` | Applications without a `TARGET` | Checking whether new applicants look different |
| `HomeCredit_columns_description.csv` | The meaning of each column | Reference |
| `sample_submission.csv` | The format of a Kaggle submission | Not used |

The target is `TARGET`. A value of 1 means the client paid late, beyond a set number of days, on at least one of the loan's first installments. That is **payment difficulty, not a confirmed loss**, so this project never calls it a default.

To get the files, see [step 3 of Run it locally](#3-download-the-data). This project is not affiliated with Home Credit.

## Approach

This is the planned design. Each part gets its own section here once it is built.

```mermaid
flowchart LR
    raw["Kaggle files"] --> features["Feature pipeline<br/>clean, summarize, join"]
    features --> training["Training pipeline<br/>train, compare, tune"]
    training --> model[("Best model")]
    model --> api["API<br/>risk, reasons, amount"]
    api --> app["Officer app<br/>approve or reject"]
```

The feature pipeline turns the history tables into one row per applicant. The training pipeline compares logistic regression, random forest, and XGBoost, and the best model serves predictions to the officer app.

## Run it locally

You need Git and a terminal that runs bash. On Windows, use WSL or Git Bash.

### 0. Install uv (if you don't have it)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Installs [uv](https://docs.astral.sh/uv/), which manages the Python version and the project's dependencies; open a new terminal afterwards and check it with `uv --version`.

### 1. Clone the repo

```bash
git clone https://github.com/rimvelvet31/home-credit-risk-classifier.git
cd home-credit-risk-classifier
```

Gets the code and moves into the project folder.

### 2. Install the dependencies

```bash
uv sync --locked
```

Creates a virtual environment in `.venv` with the exact versions pinned in `uv.lock`, and stops with an error instead of changing them if the lock file is out of date.

### 3. Download the data

The files are not in this repo, because the competition rules don't allow sharing them. First, sign in to Kaggle, join the [Home Credit Default Risk](https://www.kaggle.com/competitions/home-credit-default-risk) competition, and accept its rules. Then run:

```bash
uvx kaggle auth login
mkdir -p data/raw
uvx kaggle competitions download home-credit-default-risk -p data/raw --unzip
```

Logs in to Kaggle and downloads 10 CSV files (about 2.5 GB) into `data/raw/`, which git ignores.

### 4. Run the checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

Looks for suspicious code, checks the formatting, and runs the tests. GitHub Actions runs the same three commands on every pull request, and `main` only accepts changes that pass.

## Limitations

- **Late payment is not default.** The target only covers a loan's first installments, so it can't say who eventually stopped paying.
- **Approved loans only.** Repayment is only known for people who got a loan, so the model may be less reliable for applicants Home Credit would have turned away.
- **No application dates.** The data can't be split by time, so the test score doesn't show how the model would hold up in a later year.
- **Assumed money figures.** The profit, loss, and affordability numbers are assumptions.

## Next steps

- [x] Set up the project, tests, and automatic checks
- [ ] Build a small end-to-end version with made-up applicants
- [ ] Deploy automatically on every merge
- [ ] Explore and clean the data
- [ ] Build the features
- [ ] Compare, tune, and deploy the model
- [ ] Finish the officer app