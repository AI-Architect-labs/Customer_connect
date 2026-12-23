# One small container for a free trial host. Production uses compose.production.yml.
FROM node:22-alpine@sha256:4e5e4d771c83a7427bf92fa7706b43a3bb0e0374ff2583319a4af2e46e05e694 AS builder
ENV NEXT_TELEMETRY_DISABLED=1 NEXT_STANDALONE=1 TRIAL_SITE=1 API_INTERNAL_ORIGIN=http://127.0.0.1:8000
WORKDIR /web
COPY apps/frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY apps/frontend/ .
RUN mkdir -p public && npm run build

FROM node:22-bookworm-slim AS node

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 NODE_ENV=production NEXT_TELEMETRY_DISABLED=1
RUN apt-get update && apt-get install -y --no-install-recommends libstdc++6 && rm -rf /var/lib/apt/lists/*
COPY --from=node /usr/local/bin/node /usr/local/bin/node
WORKDIR /app
COPY infra/docker/runtime.lock .
RUN pip install --no-deps --no-cache-dir -r runtime.lock && pip check && useradd --uid 10001 --create-home app
COPY apps/__init__.py apps/__init__.py
COPY apps/backend apps/backend
COPY scripts scripts
RUN mkdir -p /app/data/uploads && chown -R app:app /app/data
COPY --from=builder --chown=app:app /web/.next/standalone /web
COPY --from=builder --chown=app:app /web/.next/static /web/.next/static
COPY --from=builder --chown=app:app /web/public /web/public
USER app
EXPOSE 10000
CMD ["python", "-m", "scripts.trial_server"]
