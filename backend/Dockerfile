# Build from the repository root: the backend needs agent_engine/ and the scarcity report.
FROM python:3.13-slim AS builder
WORKDIR /build
COPY backend/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.13-slim AS runtime
ARG APP_ENV=production
ENV APP_ENV=${APP_ENV} \
    PYTHONPATH=/srv:/srv/backend \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /srv
COPY --from=builder /install /usr/local
COPY agent_engine agent_engine
COPY backend/app backend/app
COPY database database
COPY alembic.ini .
COPY traces/reports/energy_scarcity.json traces/reports/energy_scarcity.json

RUN useradd --system --no-create-home app && chown -R app:app /srv
USER app
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=10 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health')"

CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'"]
