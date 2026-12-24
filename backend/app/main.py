import logging
import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from .api.routes import routers
from .core import errors
from .core.config import get_settings
from .core.security import hash_password
from .models import db as m
from .services.benchmark import fail_orphans

logging.basicConfig(level=logging.INFO, format='{"time":"%(asctime)s","level":"%(levelname)s",'
                                               '"logger":"%(name)s","msg":"%(message)s"}')
log = logging.getLogger("agentbench")


def bootstrap_admin() -> None:
    settings = get_settings()
    if not settings.auth_enabled:
        return
    with m.SessionLocal() as db:
        if db.scalar(select(m.User).limit(1)):
            return
        if len(settings.admin_password) < 10:
            raise RuntimeError("AUTH_ENABLED=true needs ADMIN_PASSWORD of at least 10 characters")
        db.add(m.User(username=settings.admin_username, role="admin",
                      password_hash=hash_password(settings.admin_password)))
        db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    bootstrap_admin()
    if not os.getenv("VERCEL"):
        fail_orphans()
    yield


app = FastAPI(title="Agent Benchmarking Platform", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=get_settings().cors_origins.split(","),
                   allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type"])
errors.register(app)


@app.middleware("http")
async def audit(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    if request.method != "GET":
        log.info("audit %s %s -> %s in %.0fms", request.method, request.url.path, response.status_code,
                 (time.perf_counter() - start) * 1000)
    return response


for router in routers:
    app.include_router(router)
