# Deployment

## Docker Compose
```bash
cp .env.example .env    # replace every <placeholder>
docker compose up --build
```
Open http://localhost:8080 and sign in with ADMIN_USERNAME / ADMIN_PASSWORD. Data persists in the
`pgdata` volume; the backend applies migrations on start. Redis is not included because nothing needs it.

Development: see the comment at the top of `docker-compose.dev.yml`.

**Status:** these Docker files have not been built or run.

## Before exposing it
Add TLS, keep the database port private, set a long SECRET_KEY, run one backend replica.
