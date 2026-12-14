"""Lets the playground demos read the passwords from .env, the same way the app does."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import get_settings  # noqa: E402

settings = get_settings()


def need(value: str, name: str) -> str:
    if not value:
        raise SystemExit(f"{name} is empty. Set it in .env (copy .env.example first).")
    return value
