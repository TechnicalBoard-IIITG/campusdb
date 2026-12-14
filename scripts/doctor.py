"""Check that this computer is ready for the CampusDB workshop.

    uv run python scripts/doctor.py

It only reads: it never changes files, containers or data, and it never prints passwords.
Each problem comes with the command that fixes it.
"""

import os
import platform
import shutil
import sys

import _common
from _common import heading, port_open_text, run, say

from app.config import env_file_exists, get_settings
from app.services import connection_advice, database_health, port_open, schema_status

PLACEHOLDER_SUFFIX = "-local"


def check_system() -> None:
    heading("System")
    say("info", f"{platform.system()} {platform.release()} ({platform.machine()})")
    if "microsoft" in platform.release().lower():
        say("info", "Running inside WSL 2")
    version = platform.python_version()
    if sys.version_info >= (3, 12):  # noqa: UP036  (someone may run it without uv)
        say("ok", f"Python {version}")
    else:
        say(
            "fail",
            f"Python {version}: CampusDB needs 3.12",
            "uv python install 3.12\nuv sync --locked",
        )
    if sys.prefix != sys.base_prefix:
        say("ok", "Running in the project environment (.venv)")
    else:
        say("warn", "Not running in the project environment", "Start commands with: uv run ...")
    uv = run(["uv", "--version"])
    if uv and uv.returncode == 0:
        say("ok", uv.stdout.strip())
    else:
        say("fail", "uv is not on PATH", "See docs/uv-guide.md (Install uv)")
    git = run(["git", "--version"])
    if git and git.returncode == 0:
        say("ok", git.stdout.strip())
    else:
        say("warn", "git is not on PATH", "See docs/windows-setup.md (Git)")
    free = shutil.disk_usage(_common.ROOT).free / 1e9
    if free < 5:
        say("warn", f"Only {free:.1f} GB free on this disk", "The database images need about 3 GB.")
    else:
        say("ok", f"{free:.0f} GB free on this disk")


def check_settings() -> None:
    heading("Settings")
    if not env_file_exists():
        say(
            "fail",
            ".env is missing",
            "Windows:  Copy-Item .env.example .env\nLinux:    cp .env.example .env",
        )
        return
    say("ok", ".env exists")
    settings = get_settings()
    if not settings.db_password:
        say("fail", "DB_PASSWORD is empty in .env")
    elif settings.db_password.endswith(PLACEHOLDER_SUFFIX):
        say("info", "The passwords are the example values. That is fine on your own laptop only.")
    if settings.db_host not in {"localhost", "127.0.0.1"}:
        say(
            "warn",
            f"DB_HOST is '{settings.db_host}'. On your laptop it is normally localhost.",
            "The name 'postgres' only works inside the Compose network (E16).",
        )
    if settings.db_port != settings.postgres_port:
        say(
            "warn",
            f"DB_PORT ({settings.db_port}) and POSTGRES_PORT ({settings.postgres_port}) differ",
            "They must be the same: Compose publishes POSTGRES_PORT, the app connects to DB_PORT.",
        )


def check_docker() -> bool:
    heading("Docker")
    version = run(["docker", "--version"])
    if version is None:
        say(
            "fail",
            "The docker command was not found",
            "Windows: install Docker Desktop (docs/windows-setup.md)\n"
            "Linux:   install Docker Engine (docs/linux-setup.md)",
        )
        return False
    say("ok", version.stdout.strip())
    info = run(
        ["docker", "info", "--format", "{{.ServerVersion}} {{.OperatingSystem}}"], timeout=20
    )
    if info is None or info.returncode != 0:
        text = (info.stderr if info else "").lower()
        if "permission denied" in text:
            say(
                "fail",
                "Docker refuses your user",
                "Linux: sudo usermod -aG docker $USER, then log out and in again",
            )
        else:
            say(
                "fail",
                "The Docker engine is not running",
                "Start Docker Desktop and wait until it says Running",
            )
        return False
    say("ok", f"Docker engine {info.stdout.strip()}")
    compose = run(["docker", "compose", "version", "--short"])
    if compose and compose.returncode == 0:
        say("ok", f"Docker Compose {compose.stdout.strip()}")
    else:
        say(
            "fail",
            "Docker Compose v2 is missing",
            "Update Docker Desktop, or install docker-compose-plugin",
        )
        return False
    config = run(["docker", "compose", "config", "--quiet"])
    if config and config.returncode != 0:
        say("fail", "compose.yaml cannot be read", (config.stderr.strip().splitlines() or [""])[-1])
    else:
        say("ok", "compose.yaml is valid with your .env")
    services = run(["docker", "compose", "ps", "--format", "{{.Service}}: {{.Status}}"])
    lines = [line for line in (services.stdout if services else "").splitlines() if line.strip()]
    if lines:
        for line in lines:
            say("ok" if "healthy" in line or "Up" in line else "warn", line)
    else:
        say("todo", "No CampusDB containers are running", "docker compose up -d")
    return True


def check_ports() -> None:
    heading("Ports on 127.0.0.1")
    settings = get_settings()
    rows = [
        ("PostgreSQL", settings.postgres_port, True),
        ("MongoDB", settings.mongo_port, False),
        ("Redis", settings.redis_port, False),
        ("Neo4j", settings.neo4j_http_port, False),
        ("Qdrant", settings.qdrant_port, False),
        ("pgAdmin", settings.pgadmin_port, False),
        ("CampusDB backend", 8000, False),
    ]
    for name, port, required in rows:
        is_open = port_open(port)
        text = port_open_text(name, port, is_open)
        if is_open:
            say("ok", text)
        else:
            say("warn" if required else "skip", text)


def check_database() -> None:
    heading("CampusDB database")
    health = database_health()
    state = health["database"]
    if state == "unavailable":
        say("fail", f"Cannot connect to {health['target']}", health.get("message", ""))
        return
    if state == "unverified":
        say("todo", f"PostgreSQL answers at {health['target']}", health["message"])
    else:
        say("ok", f"Connected to {health['target']}")
    try:
        schema = schema_status()
    except Exception as error:  # noqa: BLE001
        say("fail", "Could not read the schema", connection_advice(error))
        return
    counts = schema["row_counts"]
    for label, present, table in (
        ("projects table (E04)", schema["projects_table"], "projects"),
        ("students table (E11)", schema["students_table"], "students"),
    ):
        if present:
            say("ok", f"{label}: {counts.get(table, 0)} rows")
        else:
            say(
                "todo",
                f"{label}: not created yet",
                "Finish the exercise, then: uv run python scripts/setup.py",
            )


def main() -> int:
    print("CampusDB doctor (read-only)")
    check_system()
    check_settings()
    check_docker()
    check_ports()
    if env_file_exists() or os.environ.get("DB_PASSWORD"):
        check_database()
    heading("More help: docs/troubleshooting.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
