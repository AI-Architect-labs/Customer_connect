FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY infra/docker/runtime.lock .
RUN pip install --no-deps --no-cache-dir -r runtime.lock && pip check && useradd --uid 10001 --create-home app
COPY apps/__init__.py apps/__init__.py
COPY apps/backend apps/backend
COPY scripts scripts
RUN mkdir -p /app/data/uploads && chown -R app:app /app/data
USER app
ARG RELEASE
LABEL org.opencontainers.image.version=$RELEASE
EXPOSE 8000
CMD ["uvicorn","apps.backend.app.main:app","--host","0.0.0.0","--port","8000","--workers","1","--proxy-headers","--forwarded-allow-ips","*","--no-access-log"]
