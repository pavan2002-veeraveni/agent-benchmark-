"""Password hashing, signed bearer tokens, role checks and a small in-memory rate limiter."""
import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from collections import defaultdict, deque

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .config import get_settings

ROLES = {"viewer": 1, "operator": 2, "admin": 3}
TOKEN_TTL = 8 * 3600
ITERATIONS = 600_000
_ephemeral = secrets.token_bytes(32)  # used if SECRET_KEY is unset: tokens die with the process
_bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    salt, digest = stored.split("$")
    actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ITERATIONS)
    return hmac.compare_digest(actual.hex(), digest)


def _sign(body: bytes) -> str:
    key = get_settings().secret_key.encode() or _ephemeral
    return hmac.new(key, body, hashlib.sha256).hexdigest()


def make_token(username: str, role: str, ttl: int = TOKEN_TTL) -> str:
    body = base64.urlsafe_b64encode(json.dumps(
        {"sub": username, "role": role, "exp": int(time.time()) + ttl}).encode())
    return f"{body.decode()}.{_sign(body)}"


def read_token(token: str) -> dict:
    body, _, signature = token.partition(".")
    if not hmac.compare_digest(_sign(body.encode()).encode(), signature.encode()):
        raise HTTPException(401, "invalid token")
    claims = json.loads(base64.urlsafe_b64decode(body))
    if claims["exp"] < time.time():
        raise HTTPException(401, "token expired")
    return claims


def require(role: str):
    def check(credentials: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> dict:
        if not get_settings().auth_enabled:
            return {"sub": "anonymous", "role": "admin"}
        if credentials is None:
            raise HTTPException(401, "authentication required")
        claims = read_token(credentials.credentials)
        if ROLES.get(claims["role"], 0) < ROLES[role]:
            raise HTTPException(403, f"{role} role required")
        return claims
    return check


_hits: dict[str, deque] = defaultdict(deque)


def rate_limit(request: Request) -> None:
    key = f"{request.client.host if request.client else '?'}:{request.url.path}"
    now, window = time.monotonic(), _hits[key]
    while window and now - window[0] > 60:
        window.popleft()
    if len(window) >= get_settings().rate_limit_per_minute:
        raise HTTPException(429, "rate limit exceeded; try again in a minute")
    window.append(now)
