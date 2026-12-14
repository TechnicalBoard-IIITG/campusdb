"""Small helpers shared by the scripts in this folder."""

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

USE_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
if os.name == "nt":
    os.system("")  # turns on ANSI colors in the Windows console

MARKS = {
    "ok": ("PASS", "32"),
    "warn": ("WARN", "33"),
    "fail": ("FAIL", "31"),
    "info": ("INFO", "36"),
    "todo": ("TODO", "35"),
    "skip": ("SKIP", "90"),
}


def say(kind: str, text: str, fix: str = "") -> None:
    label, color = MARKS[kind]
    tag = f"\033[{color}m{label}\033[0m" if USE_COLOR else label
    print(f"  {tag}  {text}")
    if fix:
        for line in fix.splitlines():
            print(f"        {line}")


def heading(text: str) -> None:
    print(f"\n{text}")


def run(command: list[str], timeout: int = 30) -> subprocess.CompletedProcess | None:
    """Run a command and capture its output. Returns None if the program is missing."""
    if shutil.which(command[0]) is None:
        return None
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=timeout, cwd=ROOT)
    except (subprocess.TimeoutExpired, OSError):
        return None


def wait_for_database(seconds: int = 60) -> Exception | None:
    """Wait until PostgreSQL accepts the application login. Returns the last error, or None."""
    from app.database import connect

    deadline = time.monotonic() + seconds
    error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            with connect():
                return None
        except Exception as exc:  # noqa: BLE001
            error = exc
            if "password authentication failed" in str(exc) or "does not exist" in str(exc):
                return exc
            time.sleep(2)
    return error


def port_open_text(name: str, port: int, is_open: bool) -> str:
    return f"{name} on 127.0.0.1:{port} {'answers' if is_open else 'is not running'}"
