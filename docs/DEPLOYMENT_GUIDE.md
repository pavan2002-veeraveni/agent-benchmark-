# Deployment Guide

This platform supports **local dev**, **staging**, and **production** Docker Compose stacks with multi-stage images, Nginx reverse proxy hardening, non-root backend execution, automatic Alembic migrations on startup, and healthchecks on every service.

## 1. Staging (Docker Compose)
```bash
cp .env.staging.example .env.staging   # replace every <placeholder>
docker compose --env-file .env.staging -f docker-compose.yml -f docker-compose.staging.yml up --build -d
```
- UI: `http://localhost:8081`
- Direct API health check: `http://127.0.0.1:8001/api/v1/health`
- Uses isolated `pgdata_staging` volume and higher rate limit (`60/min`).

## 2. Production (Docker Compose)
```bash
cp .env.production.example .env.production   # replace every <placeholder>
docker compose --env-file .env.production -f docker-compose.yml -f docker-compose.prod.yml up --build -d
```
- UI + proxied API: `http://localhost:8080`
- Uses isolated `pgdata_prod` volume, `restart: always`, container resource limits, `no-new-privileges`, log rotation, mandatory `SECRET_KEY` / `ADMIN_PASSWORD` / `CORS_ORIGINS`, and Nginx gzip + security headers + immutable asset caching.

## 3. Development
See the comment at the top of `docker-compose.dev.yml` for running PostgreSQL + backend in Docker with Vite locally.

## 4. Direct Frontend Environment Builds
```bash
cd frontend
npm run build:staging   # Type-checks and builds with --mode staging
npm run build:prod      # Type-checks and builds with --mode production
```

## 5. CI Verification
Every push to `main` runs [.github/workflows/ci.yml](.github/workflows/ci.yml), which verifies:
1. **Backend & Engine Tests** (PostgreSQL 16, Alembic migrations, `pytest -v`, reactive CLI check)
2. **Frontend Tests & Build** (Vitest, staging build, production build)
3. **Docker Build & Production Smoke Test** (validates base/staging/prod compose configs, builds staging & prod images, starts the full production Docker Compose stack, waits for all healthchecks, and verifies UI, health, auth, tasks, guide, and energy-scarcity endpoints through Nginx)

## Before Exposing Publicly
- Terminate TLS in front of Nginx (Caddy, Traefik, or cloud load balancer).
- Keep PostgreSQL on the `internal` Docker network only (no published DB port).
- Generate strong `SECRET_KEY` (`openssl rand -hex 32`) and `ADMIN_PASSWORD`.
- Run one backend replica (in-memory benchmark executor and rate limiter live per process).
