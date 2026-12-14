"""Test setup.

The tests never touch the application database. They use the separate test database
from .env (TEST_DB_NAME, TEST_DB_USER), and they check that it really is a different
database before they drop or empty anything.

A test that reaches an unfinished exercise is reported as SKIPPED with the reason
"incomplete exercise Exx", not as a failure. Run: uv run pytest
"""

import psycopg
import pytest

from app import database
from app.config import get_settings
from app.database import ExerciseIncomplete, apply_schema, connect

TABLES = ("projects_large", "projects", "students")

settings = get_settings()
if settings.test_db_name == settings.db_name or "test" not in settings.test_db_name.lower():
    pytest.exit(
        f"Refusing to run: TEST_DB_NAME ({settings.test_db_name!r}) must contain 'test' and differ "
        f"from DB_NAME ({settings.db_name!r}). The tests delete data in the test database.",
        returncode=2,
    )

database.use_test_database(True)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if call.excinfo is not None and call.excinfo.errisinstance(ExerciseIncomplete):
        error = call.excinfo.value
        report.outcome = "skipped"
        report.longrepr = (
            str(item.path),
            item.location[1] or 0,
            f"incomplete exercise {error.exercise_id}",
        )


@pytest.fixture(scope="session")
def schema() -> dict[str, str]:
    """Rebuilds the schema in the test database once per run. Returns the state of each SQL file."""
    try:
        conn = connect()
    except psycopg.OperationalError as error:
        pytest.skip(
            f"test database not reachable ({settings.describe(test=True)}): "
            f"{str(error).splitlines()[0]}. Start it with: docker compose up -d postgres"
        )
    with conn:
        conn.autocommit = True
        name = conn.execute("SELECT current_database() AS name").fetchone()["name"]
        if name != settings.test_db_name or name == settings.db_name:
            pytest.exit(f"Connected to {name!r}, not the test database. Stopping.", returncode=2)
        for table in TABLES:
            conn.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
        results = apply_schema(conn)
    errors = [f"{r.file}: {r.message}" for r in results if r.status == "error"]
    if errors:
        pytest.fail("A SQL file has an error: " + "; ".join(errors), pytrace=False)
    return {r.exercise: r.status for r in results}


@pytest.fixture
def db(schema) -> dict[str, str]:
    """Empties the tables before each test."""
    with connect() as conn:
        present = [t for t in TABLES if database.table_exists(conn, t)]
        if present:
            conn.execute(f"TRUNCATE {', '.join(present)} RESTART IDENTITY CASCADE")
    return schema


def require(schema: dict[str, str], exercise: str) -> None:
    if schema.get(exercise) != "applied":
        raise ExerciseIncomplete(exercise, "its SQL file still has TODO lines")


@pytest.fixture
def projects_db(db):
    require(db, "E04")
    return db


@pytest.fixture
def students_db(projects_db):
    require(projects_db, "E11")
    return projects_db


@pytest.fixture
def metadata_db(projects_db):
    require(projects_db, "E12")
    return projects_db


def insert_project(name, category="Other", status="Planned", description="", created_at=None):
    with connect() as conn:
        if created_at:
            return conn.execute(
                "INSERT INTO projects (name, description, category, status, created_at) "
                "VALUES (%s, %s, %s, %s, %s) RETURNING *",
                (name, description, category, status, created_at),
            ).fetchone()
        return conn.execute(
            "INSERT INTO projects (name, description, category, status) VALUES (%s, %s, %s, %s) RETURNING *",
            (name, description, category, status),
        ).fetchone()


def insert_student(name, email=None):
    email = email or name.lower().replace(" ", ".") + "@campus.example"
    with connect() as conn:
        return conn.execute(
            "INSERT INTO students (full_name, email, branch, year) VALUES (%s, %s, 'CSE', 2) RETURNING *",
            (name, email),
        ).fetchone()


def scalar(sql, params=None):
    with connect() as conn:
        row = conn.execute(sql, params).fetchone()
        return next(iter(row.values()))
