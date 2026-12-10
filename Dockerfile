FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AARA_MODEL_PROVIDER=mock

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.11.31 /uv /uvx /bin/
COPY pyproject.toml uv.lock README.md ./
COPY src ./src

RUN uv sync --frozen --no-dev --no-cache

USER 65532:65532
EXPOSE 8000

CMD ["/app/.venv/bin/uvicorn", "architecture_review_agent.api:app", "--host", "0.0.0.0", "--port", "8000"]
