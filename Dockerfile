FROM ghcr.io/astral-sh/uv:0.13.13 AS uv

FROM python:3.15-slim AS builder
COPY --from=uv /uv /bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=0
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project


FROM python:3.15-slim
WORKDIR /app
RUN useradd --system --uid 10001 appuser
COPY --from=builder /app/.venv .venv
COPY app ./app
ENV PATH="/app/.venv/bin:$PATH"
USER 10001
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]