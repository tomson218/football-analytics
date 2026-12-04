FROM python:3.14-slim AS base

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080

# Setup an app user so the container doesn't run as the root user
RUN useradd app
USER app

# docker compose mounts the source code and reloads it on change
FROM base AS development
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8080", "--reload"]

# Published by CD to ghcr.io
FROM base AS production
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8080"]
