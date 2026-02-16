"""Compatibility entrypoint so `uvicorn main:app` (e.g. an existing Render start command) keeps working.

The application lives in the `app` package; prefer `uvicorn app.main:app`.
"""
from app.main import app  # noqa: F401
