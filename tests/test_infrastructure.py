"""Checks of the Docker files. These read the files and run without Docker."""

import re

import pytest
import yaml

from app.config import ROOT

COMPOSE = yaml.safe_load((ROOT / "compose.yaml").read_text(encoding="utf-8"))
APP = yaml.safe_load((ROOT / "compose.app.yaml").read_text(encoding="utf-8"))
SERVICES = COMPOSE["services"]


def test_expected_services_and_profiles():
    profiles = {name: tuple(s.get("profiles", [])) for name, s in SERVICES.items()}
    assert profiles == {
        "postgres": (),
        "mongodb": ("document",),
        "redis": ("cache",),
        "neo4j": ("graph",),
        "qdrant": ("vector",),
        "pgadmin": ("tools",),
    }


@pytest.mark.parametrize("name", list(SERVICES))
def test_images_are_pinned(name):
    image = SERVICES[name]["image"]
    assert ":" in image and not image.endswith(":latest"), image
    assert re.search(r":v?\d+\.\d+", image), f"{image} needs an exact version"


@pytest.mark.parametrize("compose", [COMPOSE, APP], ids=["compose", "app"])
def test_ports_are_local_only(compose):
    for name, service in compose["services"].items():
        for port in service.get("ports", []):
            assert str(port).startswith("127.0.0.1:"), f"{name} publishes {port} on every interface"


@pytest.mark.parametrize("compose", [COMPOSE, APP], ids=["compose", "app"])
def test_no_privileged_containers_or_docker_socket(compose):
    for name, service in compose["services"].items():
        assert not service.get("privileged"), name
        assert "network_mode" not in service, name
        for volume in service.get("volumes", []):
            assert "docker.sock" not in str(volume), name


def test_data_lives_in_named_volumes():
    declared = set(COMPOSE["volumes"])
    for name, service in SERVICES.items():
        named = [v.split(":")[0] for v in service.get("volumes", []) if not v.startswith(".")]
        assert named, f"{name} has no named volume"
        assert set(named) <= declared


def test_postgres_has_a_healthcheck():
    assert "healthcheck" in SERVICES["postgres"]


def test_env_example_has_every_variable():
    text = "\n".join(
        (ROOT / name).read_text(encoding="utf-8")
        for name in ("compose.yaml", "compose.app.yaml", "practice/compose.practice.yaml")
    )
    used = set(re.findall(r"(?<!\$)\$\{([A-Z0-9_]+)", text))
    example = (ROOT / ".env.example").read_text(encoding="utf-8")
    defined = set(re.findall(r"^([A-Z0-9_]+)=", example, re.M))
    assert used <= defined, f"missing in .env.example: {sorted(used - defined)}"


def test_shell_and_init_files_use_lf():
    for path in (ROOT / "infrastructure").rglob("*"):
        if path.is_file():
            assert b"\r\n" not in path.read_bytes(), f"{path} has Windows line endings"


def test_gitattributes_forces_lf_for_scripts():
    text = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "*.sh" in text and "eol=lf" in text


def unfinished(text: str, exercise: str) -> bool:
    """True when the TODO of the exercise is still there (ignores the reference answer's notes)."""
    without_notes = re.sub(r"STARTER\n.*?END SOLUTION", "", text, flags=re.S)
    return f"TODO {exercise}" in without_notes


def test_e02_practice_service():
    text = (ROOT / "practice" / "compose.practice.yaml").read_text(encoding="utf-8")
    if unfinished(text, "E02"):
        pytest.skip("incomplete exercise E02")
    service = yaml.safe_load(text)["services"]["postgres-practice"]
    assert service["ports"] == ["127.0.0.1:5433:5432"]
    assert service["volumes"] == ["practice-data:/var/lib/postgresql/data"]


def test_e16_dockerfile():
    text = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    if unfinished(text, "E16"):
        pytest.skip("incomplete exercise E16")
    instructions = [
        line.split()[0] for line in text.splitlines() if line and not line.startswith("#")
    ]
    assert "USER" in instructions, "the server must not run as root"
    assert "WORKDIR" in instructions
    lock_copy = text.index("uv.lock")
    assert lock_copy < text.index("COPY app"), (
        "copy the lock file before the code, for the build cache"
    )


def test_dockerignore_keeps_secrets_out():
    ignored = (ROOT / ".dockerignore").read_text(encoding="utf-8").split()
    assert ".env" in ignored and ".venv" in ignored
