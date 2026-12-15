# ---- Base ----
FROM python:3.14-slim AS base

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH=/app/src

WORKDIR /app

# ---- Dependencies ----
FROM base AS builder

COPY pyproject.toml uv.lock ./

RUN uv sync --locked --no-dev --no-install-project

# ---- Production ----
FROM base AS production

RUN groupadd --system app && \
    useradd --system --gid app --create-home app

COPY --from=builder /opt/venv /opt/venv

COPY --chown=app:app . .

RUN mkdir -p /app/data/uploads && \
    chown -R app:app /app/data

USER app

EXPOSE 5000

CMD ["uvicorn", "server.main:app", "--host", "0.0.0.0", "--port", "5000"]
