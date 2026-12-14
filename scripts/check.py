"""Check your workshop exercises.

    uv run python scripts/check.py           check every exercise
    uv run python scripts/check.py E05       check one exercise (or several: E05 E06)

Database checks run inside a transaction that is rolled back: they never change your data.
The Docker checks (E01, E02, E16) run here, in your terminal, and the result is saved
to .workshop/progress.json so the Workshop Progress page can show it.
The backend itself never talks to Docker.
"""

import argparse
import json
import urllib.request
from datetime import UTC, datetime

import _common  # noqa: F401  (adds the project folder to sys.path)
from _common import heading, run, say

from app import exercises
from app.services import PROGRESS_FILE, port_open, read_progress_file

KIND = {"done": "ok", "failed": "fail", "blocked": "warn", "pending": "todo"}


def docker_ready() -> str | None:
    """Returns None when Docker works, or a message that says how to fix it."""
    result = run(["docker", "info", "--format", "{{.ServerVersion}}"], timeout=20)
    if result is None:
        return "The docker command is not installed or not on PATH. See docs/windows-setup.md."
    if result.returncode != 0:
        return "Docker is installed but the engine is not running. Start Docker Desktop and wait."
    return None


def check_e01() -> tuple[bool, str]:
    problem = docker_ready()
    if problem:
        return False, problem
    result = run(["docker", "image", "ls", "--format", "{{.Repository}}"])
    images = set((result.stdout if result else "").split())
    missing = [name for name in ("hello-world", "alpine") if name not in images]
    if missing:
        return False, (
            f"Image not found: {', '.join(missing)}. Run: docker run --rm hello-world  "
            "and  docker run --rm -it alpine sh"
        )
    return True, "Docker runs, and hello-world and alpine are on this machine."


def compose_config(*files: str) -> tuple[dict | None, str]:
    command = ["docker", "compose"]
    for file in files:
        command += ["-f", file]
    result = run([*command, "config", "--format", "json"], timeout=30)
    if result is None:
        return None, "docker compose did not run."
    if result.returncode != 0:
        return None, "The Compose file is not valid: " + result.stderr.strip().splitlines()[-1]
    return json.loads(result.stdout), ""


def check_e02() -> tuple[bool, str]:
    problem = docker_ready()
    if problem:
        return False, problem
    config, error = compose_config("practice/compose.practice.yaml")
    if config is None:
        return False, error
    service = config.get("services", {}).get("postgres-practice")
    if not service:
        return False, "There is no service called postgres-practice."
    ports = service.get("ports", [])
    if not any(str(p.get("published")) == "5433" and p.get("target") == 5432 for p in ports):
        return False, "Publish container port 5432 on host port 5433."
    if not all(p.get("host_ip") == "127.0.0.1" for p in ports):
        return False, "Publish the port on 127.0.0.1 only, so other computers cannot reach it."
    volumes = service.get("volumes", [])
    if not any(
        v.get("type") == "volume"
        and v.get("source") == "practice-data"
        and v.get("target") == "/var/lib/postgresql/data"
        for v in volumes
    ):
        return False, "Mount the named volume practice-data at /var/lib/postgresql/data."
    if not port_open(5433):
        return False, (
            "The file is correct. Now start it: "
            "docker compose -f practice/compose.practice.yaml up -d"
        )
    return True, "The practice database runs on 127.0.0.1:5433 with a named volume."


def check_e16() -> tuple[bool, str]:
    problem = docker_ready()
    if problem:
        return False, problem
    config, error = compose_config("compose.yaml", "compose.app.yaml")
    if config is None:
        return False, error
    try:
        with urllib.request.urlopen("http://127.0.0.1:8001/api/health", timeout=5) as response:
            health = json.load(response)
    except OSError:
        return False, (
            "Nothing answers at http://127.0.0.1:8001. Run: "
            "docker compose -f compose.yaml -f compose.app.yaml up -d --build app"
        )
    result = run(
        [
            "docker",
            "compose",
            "-f",
            "compose.yaml",
            "-f",
            "compose.app.yaml",
            "exec",
            "-T",
            "app",
            "id",
            "-u",
        ]
    )
    if result is None or result.returncode != 0:
        return False, "Could not run a command in the app container. Is it running?"
    if result.stdout.strip() == "0":
        return False, "The app container runs as root. Add a USER instruction to the Dockerfile."
    if health.get("database") != "connected":
        return False, (
            "The container runs, but it cannot use the database: "
            + health.get("message", health.get("database", ""))
        )
    return True, "The containerized backend answers on port 8001, as a non-root user."


DOCKER_CHECKS = {"E01": check_e01, "E02": check_e02, "E16": check_e16}


def save_docker_result(exercise_id: str, passed: bool, message: str) -> None:
    data = read_progress_file()
    data.setdefault("docker", {})[exercise_id] = {
        "passed": passed,
        "message": message,
        "checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    PROGRESS_FILE.parent.mkdir(exist_ok=True)
    PROGRESS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("exercises", nargs="*", metavar="EXX", help="exercise ids, for example E05")
    args = parser.parse_args()

    chosen = []
    for exercise_id in args.exercises or [e.id for e in exercises.EXERCISES]:
        exercise = exercises.find(exercise_id)
        if exercise is None:
            say("fail", f"There is no exercise called {exercise_id}. Use E00 to E16.")
            return 2
        chosen.append(exercise)

    heading("CampusDB exercises")
    counts = {"done": 0, "failed": 0, "blocked": 0, "pending": 0}
    for exercise in chosen:
        if exercise.id in DOCKER_CHECKS:
            passed, message = DOCKER_CHECKS[exercise.id]()
            save_docker_result(exercise.id, passed, message)
        result = exercises.verify(exercise)
        counts[result["status"]] += 1
        optional = " (optional)" if exercise.optional else ""
        say(KIND[result["status"]], f"{exercise.id} {exercise.title}{optional}", result["message"])

    heading(
        f"Done {counts['done']}, not right yet {counts['failed']}, "
        f"waiting {counts['blocked']}, to do {counts['pending']}"
    )
    if len(chosen) == 1 and counts["done"] == 0:
        print(f"  Guide: {chosen[0].docs}")
    return 1 if counts["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
