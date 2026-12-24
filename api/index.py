"""Vercel Python serverless entrypoint exposing the FastAPI application."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for path in (str(ROOT), str(ROOT / "backend")):
    if path not in sys.path:
        sys.path.insert(0, path)

from app.main import app  # noqa: E402,F401
