# Build from the repository root: the backend needs agent_engine/.
FROM python:3.13-slim
WORKDIR /srv
ENV PYTHONPATH=/srv:/srv/backend PYTHONUNBUFFERED=1
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY agent_engine agent_engine
COPY backend/app backend/app
COPY database database
COPY alembic.ini .
RUN useradd --system app
USER app
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --retries=10 CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/v1/health')"
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
