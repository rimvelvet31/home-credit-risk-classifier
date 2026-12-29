FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.12.23 /uv /bin/

WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH"

# 1. Packages first, because they rarely change
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

# 2. Then the code, because it changes often
COPY README.md ./
COPY src/ src/
COPY sample_data/ sample_data/
RUN uv sync --locked --no-dev

# 3. Train the placeholder model on the made-up applicants
RUN python -m credit_risk.features sample_data
RUN python -m credit_risk.train

# 4. Run as a normal user, not as root
RUN useradd --create-home officer
USER officer

CMD ["uvicorn", "credit_risk.predict:app", "--host", "0.0.0.0", "--port", "8000"]