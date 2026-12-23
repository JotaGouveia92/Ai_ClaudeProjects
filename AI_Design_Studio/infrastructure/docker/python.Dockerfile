# Build from the workspace root: docker build -f infrastructure/docker/python.Dockerfile --target api .
FROM python:3.13-slim-trixie AS build
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
RUN pip install --no-cache-dir uv==0.11.32
COPY pyproject.toml uv.lock ./
COPY apps/api apps/api
COPY apps/worker apps/worker
COPY packages packages
# Each image installs only its own service, so the API image has no AI SDK in it.
RUN uv sync --frozen --no-dev --no-editable --package studio-api && mv .venv /venv-api
RUN uv sync --frozen --no-dev --no-editable --package studio-worker && mv .venv /venv-worker

FROM python:3.13-slim-trixie AS base
RUN useradd --system --uid 10001 studio
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PATH=/app/.venv/bin:$PATH
USER studio

FROM base AS api
COPY --from=build /venv-api /app/.venv
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "--factory", "studio_api.app:app_from_env", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]

FROM base AS worker
COPY --from=build /venv-worker /app/.venv
CMD ["python", "-m", "studio_worker.main"]
