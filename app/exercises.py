import platform
import sys
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from decimal import Decimal

import psycopg
from psycopg import errors
from psycopg.types.json import Jsonb

from app import queries
from app.config import ROOT, env_file_exists, get_settings
from app.database import ExerciseIncomplete, column_exists, connect, sandbox, table_exists
from app.services import connection_advice, port_open, read_progress_file

PREFIX = "__verify__ "


class VerifyFailed(Exception):
    pass


def expect(condition: object, message: str) -> None:
    if not condition:
        raise VerifyFailed(message)


@dataclass
class Exercise:
    id: str
    title: str
    objective: str
    concept: str
    file: str
    function: str
    expected: str
    unlocks: str
    hints: list[str]
    verify_command: str
    docs: str
    kind: str = "database"
    optional: bool = False
    check: Callable[[], str] | None = field(default=None, repr=False)

    def public(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "objective": self.objective,
            "concept": self.concept,
            "file": self.file,
            "function": self.function,
            "expected": self.expected,
            "unlocks": self.unlocks,
            "hints": self.hints,
            "verify_command": self.verify_command,
            "docs": self.docs,
            "kind": self.kind,
            "optional": self.optional,
        }


# ---------------------------------------------------------------------------
# Helpers for checks. Every database check runs inside sandbox(): the work is
# rolled back at the end, so a check never changes your data.
# ---------------------------------------------------------------------------


def fixture(
    conn: psycopg.Connection,
    label: str,
    category: str = "Other",
    status: str = "Planned",
    description: str = "",
    created_at: str | None = None,
) -> dict:
    if created_at:
        return conn.execute(
            "INSERT INTO projects (name, description, category, status, created_at) "
            "VALUES (%s, %s, %s, %s, %s) RETURNING *",
            (PREFIX + label, description, category, status, created_at),
        ).fetchone()
    return conn.execute(
        "INSERT INTO projects (name, description, category, status) "
        "VALUES (%s, %s, %s, %s) RETURNING *",
        (PREFIX + label, description, category, status),
    ).fetchone()


def student_fixture(conn: psycopg.Connection, label: str) -> dict:
    return conn.execute(
        "INSERT INTO students (full_name, email, branch, year) VALUES (%s, %s, 'CSE', 2) RETURNING *",
        (PREFIX + label, f"verify.{label.lower().replace(' ', '.')}@campus.example"),
    ).fetchone()


def rejected(conn: psycopg.Connection, sql: str, params: tuple, message: str) -> None:
    try:
        with conn.transaction():
            conn.execute(sql, params)
    except errors.IntegrityError:
        return
    raise VerifyFailed(message)


def count(conn: psycopg.Connection, table: str) -> int:
    return conn.execute(f"SELECT COUNT(*) AS n FROM {table}").fetchone()["n"]


def fixture_ids(rows: list[dict]) -> set[int]:
    return {row["id"] for row in rows if str(row.get("name", "")).startswith(PREFIX)}


def require_projects_table(conn: psycopg.Connection) -> None:
    if not table_exists(conn, "projects"):
        raise ExerciseIncomplete("E04", "The projects table does not exist yet.")


def require_students(conn: psycopg.Connection) -> None:
    require_projects_table(conn)
    if not table_exists(conn, "students") or not column_exists(conn, "projects", "owner_id"):
        raise ExerciseIncomplete("E11", "The students table or projects.owner_id is missing.")


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


def check_e00() -> str:
    expect(
        sys.version_info >= (3, 12),
        f"Python {platform.python_version()} is running, but CampusDB needs 3.12. "
        "Run: uv python install 3.12, then uv sync --locked.",
    )
    expect(
        sys.prefix != sys.base_prefix,
        "Python is not running in the project environment. "
        "Start commands with 'uv run', for example: uv run fastapi dev app/main.py",
    )
    expect((ROOT / "uv.lock").exists(), "uv.lock is missing. Clone the repository again.")
    if not env_file_exists():
        raise ExerciseIncomplete(
            "E00", ".env is missing. Run: Copy-Item .env.example .env (Linux: cp .env.example .env)"
        )
    return f"Python {platform.python_version()} runs in the project environment and .env exists."


def docker_check(exercise_id: str) -> Callable[[], str]:
    def check() -> str:
        record = read_progress_file().get("docker", {}).get(exercise_id)
        if not record:
            raise ExerciseIncomplete(exercise_id, "No result yet from scripts/check.py.")
        expect(record.get("passed"), record.get("message", "The last check failed."))
        return f"{record.get('message', 'Passed.')} (checked {record.get('checked_at', '')})"

    return check


def check_e03() -> str:
    row = queries.check_connection()
    expect(row, "The query ran but returned no row. It must return exactly one row.")
    return f"Connected to {get_settings().describe()}; the health check returned a row."


def check_e04() -> str:
    with sandbox() as conn:
        expect(
            table_exists(conn, "projects"),
            "There is no projects table yet. Finish sql/schema.sql, remove the TODO lines, "
            "then run: uv run python scripts/setup.py",
        )
        columns = {
            row["column_name"]: row
            for row in conn.execute(
                "SELECT column_name, data_type, is_identity FROM information_schema.columns "
                "WHERE table_schema = current_schema() AND table_name = 'projects'"
            ).fetchall()
        }
        for name in ("id", "name", "description", "category", "status", "created_at"):
            expect(name in columns, f"The column '{name}' is missing from projects.")
        expect(columns["id"]["is_identity"] == "YES", "id must be an identity column.")
        row = conn.execute(
            "INSERT INTO projects (name, category) VALUES (%s, 'Systems') RETURNING *",
            (PREFIX + "E04 defaults",),
        ).fetchone()
        expect(row["status"] == "Planned", "When no status is given, status must be 'Planned'.")
        expect(row["description"] == "", "When no description is given, it must be '' (empty).")
        rejected(
            conn,
            "INSERT INTO projects (name, category) VALUES (NULL, 'Systems')",
            (),
            "A project without a name was accepted: name needs NOT NULL.",
        )
        rejected(
            conn,
            "INSERT INTO projects (name, category) VALUES (%s, 'Systems')",
            (PREFIX + "E04 defaults",),
            "Two projects with the same name were accepted.",
        )
        rejected(
            conn,
            "INSERT INTO projects (name, category) VALUES (%s, NULL)",
            (PREFIX + "E04 no category",),
            "A project without a category was accepted.",
        )
        rejected(
            conn,
            "INSERT INTO projects (name, category) VALUES (%s, 'Cooking')",
            (PREFIX + "E04 bad category",),
            "The category 'Cooking' was accepted: add a CHECK.",
        )
        rejected(
            conn,
            "INSERT INTO projects (name, category, status) VALUES (%s, 'Other', 'Done')",
            (PREFIX + "E04 bad status",),
            "The status 'Done' was accepted: add a CHECK.",
        )
        rejected(
            conn,
            "INSERT INTO projects (name, category, status) VALUES (%s, 'Other', NULL)",
            (PREFIX + "E04 null status",),
            "A NULL status was accepted: status needs NOT NULL.",
        )
        rejected(
            conn,
            "INSERT INTO projects (name, category, description) VALUES (%s, 'Other', NULL)",
            (PREFIX + "E04 null description",),
            "A NULL description was accepted.",
        )
    return "projects has every column, the defaults work, and invalid rows are rejected."


def check_e05() -> str:
    from app import routes
    from app.schemas import ProjectCreate

    with sandbox() as conn:
        require_projects_table(conn)
        row = queries.create_project(
            PREFIX + "E05", "Made by the E05 check", "Web Development", "In Progress"
        )
        expect(
            isinstance(row, dict) and row.get("id"),
            "create_project returned nothing. Does the query end with RETURNING *?",
        )
        expect(
            row["name"] == PREFIX + "E05"
            and row["description"] == "Made by the E05 check"
            and row["category"] == "Web Development"
            and row["status"] == "In Progress",
            "The values went into the wrong columns. Check the order of the columns and %s.",
        )
        made = routes.add_project(ProjectCreate(name=PREFIX + "E05 route", category="Systems"))
        expect(
            made and made.get("name") == PREFIX + "E05 route",
            "The POST route did not return the new project.",
        )
    return "create_project inserts a row and returns it, and POST /api/projects uses it."


def check_e06() -> str:
    with sandbox() as conn:
        require_projects_table(conn)
        older = fixture(conn, "E06 older", created_at="2999-01-01")
        newer = fixture(conn, "E06 newer", created_at="2999-01-02")
        rows = queries.list_projects(5)
        expect(rows, "list_projects returned no rows.")
        expect(
            {"id", "name", "category", "status", "created_at"} <= rows[0].keys(),
            "Some columns are missing. Return every column.",
        )
        expect(
            rows[0]["id"] == newer["id"] and rows[1]["id"] == older["id"],
            "The newest project must come first. Sort by created_at, newest first.",
        )
        expect(len(queries.list_projects(1)) == 1, "The LIMIT is not used.")
        total = count(conn, "projects")
        expect(len(queries.list_projects(total + 5)) == total, "Some projects are missing.")
    return "list_projects returns every project, newest first, and respects the limit."


def check_e07() -> str:
    with sandbox() as conn:
        require_projects_table(conn)
        arm = fixture(conn, "E07 Robot Arm", "Systems", "Planned", "servo control")
        vision = fixture(conn, "E07 robot vision", "Machine Learning", "Completed")
        garden = fixture(conn, "E07 Garden sensor", "Other", "Planned", "a ROBOT-free garden")
        weather = fixture(conn, "E07 Weather app", "Mobile Development", "Planned")
        found = fixture_ids(queries.search_projects("ROBOT", None, None, 500))
        expect(
            found == {arm["id"], vision["id"], garden["id"]},
            "Searching 'ROBOT' must find matches in names and descriptions, in any letter case.",
        )
        rows = queries.search_projects("robot", "Systems", None, 500)
        expect(
            fixture_ids(rows) == {arm["id"]} and all(r["category"] == "Systems" for r in rows),
            "The category filter does not work.",
        )
        rows = queries.search_projects("robot", None, "Completed", 500)
        expect(
            fixture_ids(rows) == {vision["id"]} and all(r["status"] == "Completed" for r in rows),
            "The status filter does not work.",
        )
        rows = queries.search_projects(None, "Mobile Development", None, 500)
        expect(weather["id"] in fixture_ids(rows), "A filter with no search text must still work.")
        expect(len(queries.search_projects("robot", None, None, 1)) == 1, "The LIMIT is not used.")
    return "Search ignores letter case, matches names and descriptions, and both filters work."


def check_e08() -> str:
    with sandbox() as conn:
        require_projects_table(conn)
        first = fixture(conn, "E08 first", "Systems", "Planned", "keep me")
        second = fixture(conn, "E08 second", "Systems", "Planned")
        row = queries.update_project(first["id"], {"status": "Completed"})
        expect(row and row["status"] == "Completed", "The status was not updated.")
        expect(
            row["description"] == "keep me" and row["name"] == first["name"],
            "Fields you did not send were changed. Keep them with COALESCE.",
        )
        other = conn.execute(
            "SELECT status FROM projects WHERE id = %s", (second["id"],)
        ).fetchone()
        expect(
            other["status"] == "Planned",
            "Another project changed too. The UPDATE needs a WHERE on the id.",
        )
        row = queries.update_project(
            first["id"], {"category": "Cybersecurity", "description": "new"}
        )
        expect(
            row["category"] == "Cybersecurity"
            and row["description"] == "new"
            and row["status"] == "Completed",
            "category and description must update as well.",
        )
        expect(
            queries.update_project(10**12, {"status": "Completed"}) is None,
            "Updating an id that does not exist must return nothing (the route answers 404).",
        )
    return (
        "Only the chosen project changes, only the fields sent change, and a missing id gives 404."
    )


def check_e09() -> str:
    with sandbox() as conn:
        require_projects_table(conn)
        doomed = fixture(conn, "E09 delete me")
        fixture(conn, "E09 keep me")
        before = count(conn, "projects")
        expect(
            queries.delete_project(doomed["id"]) is True,
            "delete_project did not report a deleted row. Return the id with RETURNING.",
        )
        expect(
            count(conn, "projects") == before - 1,
            "More than one project was deleted! The DELETE needs a WHERE on the id.",
        )
        expect(
            queries.delete_project(doomed["id"]) is False,
            "Deleting an id that no longer exists must return False (the route answers 404).",
        )
    return "Exactly one project is deleted, and a missing id gives 404."


def check_e10() -> str:
    with sandbox() as conn:
        require_projects_table(conn)
        fixture(conn, "E10 a", "Systems", "Completed")
        fixture(conn, "E10 b", "Systems", "Planned")
        fixture(conn, "E10 c", "Cybersecurity", "In Progress")
        rows = conn.execute("SELECT category, status FROM projects").fetchall()
        expected = Counter(row["category"] for row in rows)
        got = queries.category_counts()
        expect(
            got and {"category", "total"} <= got[0].keys(),
            "category_counts must return columns named category and total.",
        )
        expect(
            {row["category"]: row["total"] for row in got} == dict(expected),
            "The counts per category are wrong. Use COUNT(*) with GROUP BY category.",
        )
        totals = [row["total"] for row in got]
        expect(totals == sorted(totals, reverse=True), "Sort by total, biggest first.")
        overview = queries.project_overview()
        expect(
            overview and {"total", "completed", "completion_rate"} <= overview.keys(),
            "project_overview must return total, completed and completion_rate.",
        )
        completed = sum(1 for row in rows if row["status"] == "Completed")
        expect(overview["total"] == len(rows), "total is wrong.")
        expect(overview["completed"] == completed, "completed is wrong.")
        rate = Decimal(str(overview["completion_rate"] or 0))
        expect(
            abs(rate - Decimal(100 * completed / len(rows))) < Decimal("0.06"),
            "completion_rate is wrong. It is a percentage rounded to 1 decimal.",
        )
    return "Category counts and the overview match the data."


def check_e11() -> str:
    with sandbox() as conn:
        require_projects_table(conn)
        expect(
            table_exists(conn, "students") and column_exists(conn, "projects", "owner_id"),
            "students or projects.owner_id is missing. Finish "
            "sql/migrations/011_students.sql, then run: uv run python scripts/setup.py",
        )
        foreign_key = conn.execute(
            """
            SELECT con.confdeltype, att.attnotnull
            FROM pg_constraint con
            JOIN pg_attribute att ON att.attrelid = con.conrelid AND att.attnum = ANY (con.conkey)
            WHERE con.contype = 'f' AND con.conrelid = 'projects'::regclass
              AND con.confrelid = 'students'::regclass AND att.attname = 'owner_id'
            """
        ).fetchone()
        expect(foreign_key, "projects.owner_id has no foreign key to students(id).")
        expect(foreign_key["confdeltype"] == "n", "Use ON DELETE SET NULL on the foreign key.")
        expect(
            not foreign_key["attnotnull"], "owner_id must allow NULL for projects with no owner."
        )
        rejected(
            conn,
            "INSERT INTO projects (name, category, owner_id) VALUES (%s, 'Other', %s)",
            (PREFIX + "E11 orphan", 10**12),
            "A project with an owner who does not exist was accepted.",
        )
        lonely = student_fixture(conn, "E11 lonely")
        busy = student_fixture(conn, "E11 busy")
        owned = fixture(conn, "E11 owned")
        unowned = fixture(conn, "E11 unowned")
        conn.execute("UPDATE projects SET owner_id = %s WHERE id = %s", (busy["id"], owned["id"]))
        students = {row["id"]: row for row in queries.list_students()}
        expect(
            lonely["id"] in students,
            "A student with no projects is missing. Which JOIN keeps rows with no match?",
        )
        expect(
            students[lonely["id"]]["project_count"] == 0
            and students[busy["id"]]["project_count"] == 1,
            "project_count is wrong.",
        )
        owners = {row["id"]: row for row in queries.projects_with_owners()}
        expect(
            owned["id"] in owners and owners[owned["id"]]["owner_name"] == busy["full_name"],
            "projects_with_owners must return each owned project with owner_name.",
        )
        expect(
            unowned["id"] not in owners,
            "Projects with no owner must not appear in "
            "projects_with_owners. Which JOIN drops rows with no match?",
        )
    return "The foreign key protects owner_id, and both JOIN queries return the right rows."


def check_e12() -> str:
    with sandbox() as conn:
        require_projects_table(conn)
        expect(
            column_exists(conn, "projects", "metadata"),
            "projects.metadata is missing. Finish sql/migrations/012_metadata.sql, "
            "then run: uv run python scripts/setup.py",
        )
        column = conn.execute(
            "SELECT data_type, is_nullable FROM information_schema.columns "
            "WHERE table_schema = current_schema() AND table_name = 'projects' "
            "AND column_name = 'metadata'"
        ).fetchone()
        expect(column["data_type"] == "jsonb", "metadata must have the type JSONB.")
        expect(column["is_nullable"] == "NO", "metadata must be NOT NULL.")
        plain = fixture(conn, "E12 plain")
        expect(plain["metadata"] == {}, "metadata must default to an empty JSON object: '{}'.")
        insert = (
            "INSERT INTO projects (name, category, metadata) VALUES (%s, 'Other', %s) RETURNING id"
        )
        rust = conn.execute(insert, (PREFIX + "E12 rust", Jsonb({"technologies": ["Rust"]})))
        rust_id = rust.fetchone()["id"]
        go = conn.execute(
            insert, (PREFIX + "E12 go", Jsonb({"technologies": ["Go"], "tags": ["Rust"]}))
        )
        go_id = go.fetchone()["id"]
        found = fixture_ids(queries.projects_by_technology("Rust"))
        expect(rust_id in found, "A project that uses Rust was not found.")
        expect(go_id not in found, "Only the technologies array counts, not tags.")
    return "metadata is a JSONB column, and the technology search finds the right projects."


def check_e13() -> str:
    settings = get_settings()
    running = [
        name
        for name, port in (("MongoDB", settings.mongo_port), ("Redis", settings.redis_port))
        if port_open(port)
    ]
    if not running:
        raise ExerciseIncomplete(
            "E13", "Neither MongoDB nor Redis is running. Start one: docker compose up -d mongodb"
        )
    return f"{' and '.join(running)} running. Explore it with the playground guide."


def check_e14() -> str:
    with sandbox() as conn:
        require_students(conn)
        fixture(conn, "E14 taken")
        email = "verify.e14.rollback@campus.example"
        student = {"full_name": PREFIX + "E14", "email": email, "branch": "CSE", "year": 2}
        try:
            queries.create_student_with_project(
                student, {"name": PREFIX + "E14 taken", "category": "Other"}
            )
        except errors.UniqueViolation:
            pass
        else:
            raise VerifyFailed("A duplicate project name was accepted. E04 needs UNIQUE on name.")
        left = conn.execute("SELECT COUNT(*) AS n FROM students WHERE email = %s", (email,))
        expect(
            left.fetchone()["n"] == 0,
            "The project failed, but the student was still created. "
            "The steps must run in one transaction.",
        )
        student["email"] = "verify.e14.ok@campus.example"
        made = queries.create_student_with_project(
            student, {"name": PREFIX + "E14 fresh", "category": "Other"}
        )
        expect(
            made["project"]["owner_id"] == made["student"]["id"],
            "The new project is not linked to the new student.",
        )
    return "Both inserts succeed together or fail together."


def check_e15() -> str:
    with sandbox() as conn:
        expect(
            table_exists(conn, "projects_large"),
            "projects_large does not exist. Run: uv run python scripts/seed.py --large",
        )
        index = conn.execute(
            """
            SELECT i.relname AS name
            FROM pg_index x
            JOIN pg_class i ON i.oid = x.indexrelid
            JOIN pg_attribute a ON a.attrelid = x.indrelid AND a.attnum = x.indkey[0]
            WHERE x.indrelid = 'projects_large'::regclass AND a.attname = 'owner_id'
            """
        ).fetchone()
        expect(
            index,
            "There is no index on projects_large(owner_id) yet. Finish "
            "sql/migrations/015_indexes.sql, then run: uv run python scripts/setup.py",
        )
        rows = count(conn, "projects_large")
    return f"Index {index['name']} exists on {rows:,} rows. Compare the plans with EXPLAIN ANALYZE."


# ---------------------------------------------------------------------------
# The exercises
# ---------------------------------------------------------------------------

EXERCISES = [
    Exercise(
        "E00",
        "Environment and Git",
        "Clone the project and run it in a reproducible Python environment.",
        "uv installs Python and the exact package versions in uv.lock into the project's own "
        ".venv. 'uv run' runs a command inside that environment.",
        ".env",
        "-",
        "This check passes when Python 3.12 runs in .venv and .env exists.",
        "The whole app",
        [
            "Run 'uv sync --locked' in the campusdb folder.",
            "Copy the settings: Copy-Item .env.example .env",
            "Start every Python command with 'uv run'.",
        ],
        "uv run python scripts/check.py E00",
        "docs/exercises/E00-environment.md",
        kind="environment",
        check=check_e00,
    ),
    Exercise(
        "E01",
        "Docker fundamentals",
        "Run your first containers and see how images become containers.",
        "An image is a read-only template. A container is a running instance of an image with "
        "its own writable layer. Containers share the Linux kernel of the host (WSL 2 on Windows).",
        "terminal",
        "-",
        "hello-world and an alpine image are on your machine.",
        "Docker is ready for the databases",
        [
            "Start Docker Desktop and wait until it says the engine is running.",
            "Run: docker run --rm hello-world",
            "Run: docker run --rm -it alpine sh  (type exit to leave)",
        ],
        "uv run python scripts/check.py E01",
        "docs/exercises/E01-docker.md",
        kind="docker",
        check=docker_check("E01"),
    ),
    Exercise(
        "E02",
        "Database infrastructure with Compose",
        "Start PostgreSQL with Docker Compose and write a Compose service yourself.",
        "Compose describes services, ports, volumes and environment variables in one file. "
        "A port mapping opens a door from your laptop into a container; a named volume keeps data.",
        "practice/compose.practice.yaml",
        "services.postgres-practice",
        "The practice service maps 127.0.0.1:5433 to 5432 and stores data in practice-data.",
        "A second PostgreSQL you control",
        [
            "A port mapping is written host_ip:host_port:container_port, in quotes.",
            "A volume line is volume_name:/path/in/container.",
            "PostgreSQL 17 keeps its data in /var/lib/postgresql/data.",
        ],
        "uv run python scripts/check.py E02",
        "docs/exercises/E02-compose.md",
        kind="docker",
        check=docker_check("E02"),
    ),
    Exercise(
        "E03",
        "Database connection",
        "Connect the backend to PostgreSQL and write a health check query.",
        "A connection needs a host, a port, a database name, a user and a password. Psycopg is "
        "the driver that sends SQL from Python to PostgreSQL.",
        "app/queries.py",
        "check_connection()",
        "The query returns one row.",
        "The database status in the top bar",
        [
            "Check DB_HOST, DB_PORT, DB_NAME, DB_USER and DB_PASSWORD in .env.",
            "A SELECT does not need a FROM clause.",
            "The smallest useful query selects one constant number.",
        ],
        "uv run python scripts/check.py E03",
        "docs/exercises/E03-connection.md",
        check=check_e03,
    ),
    Exercise(
        "E04",
        "Schema design",
        "Design the projects table with types, keys, defaults and constraints.",
        "Constraints stop bad data at the door: NOT NULL, DEFAULT, UNIQUE and CHECK. An identity "
        "column numbers the rows for you.",
        "sql/schema.sql",
        "CREATE TABLE projects",
        "Valid rows are accepted; rows with a missing name or an unknown category are rejected.",
        "Running setup, then every project feature",
        [
            "Each column is: name, type, then constraints.",
            "CHECK (column IN ('a', 'b')) allows only the listed values.",
            "DEFAULT gives the value used when an INSERT leaves the column out.",
            "After editing, run: uv run python scripts/setup.py",
        ],
        "uv run python scripts/check.py E04",
        "docs/exercises/E04-schema.md",
        check=check_e04,
    ),
    Exercise(
        "E05",
        "Create projects",
        "Insert a project with a parameterized query and return it with HTTP 201.",
        "POST sends JSON in the request body. Pydantic validates it, then INSERT ... RETURNING "
        "adds the row and gives it back in one round trip.",
        "app/queries.py and app/routes.py",
        "create_project() and add_project()",
        "A new project appears in the table after you save the form.",
        "The New project button",
        [
            "INSERT INTO table (columns) VALUES (placeholders)",
            "Never put values into the SQL text: always use %s.",
            "In the route, project.name, project.category and so on hold the validated values.",
        ],
        "uv run python scripts/check.py E05",
        "docs/exercises/E05-create.md",
        check=check_e05,
    ),
    Exercise(
        "E06",
        "Read projects",
        "Return all projects as a list, newest first.",
        "SELECT returns a result set. Psycopg turns each row into a Python dictionary and FastAPI "
        "turns the list into JSON.",
        "app/queries.py",
        "list_projects()",
        "The Projects page lists every project.",
        "The Projects table and the Overview",
        [
            "SELECT * returns every column.",
            "ORDER BY column DESC sorts from high to low.",
            "Sort by two columns with a comma between them.",
        ],
        "uv run python scripts/check.py E06",
        "docs/exercises/E06-read.md",
        check=check_e06,
    ),
    Exercise(
        "E07",
        "Search and filter",
        "Filter projects by text, category and status with query parameters.",
        "Query parameters (?q=robot&status=Completed) carry filters. WHERE keeps matching rows; "
        "ILIKE matches a pattern in any letter case.",
        "app/queries.py",
        "search_projects()",
        "The search box and both filters work.",
        "Search and filters on the Projects page",
        [
            "Combine conditions with AND.",
            "(%(status)s::text IS NULL OR status = %(status)s) makes a filter optional.",
            "Keep ORDER BY and LIMIT after the WHERE clause.",
        ],
        "uv run python scripts/check.py E07",
        "docs/exercises/E07-search.md",
        check=check_e07,
    ),
    Exercise(
        "E08",
        "Update projects",
        "Change only the fields that were sent, for one project.",
        "PATCH sends a partial change to one resource, named by its id in the path. UPDATE ... "
        "WHERE changes only the matching row; a missing row means HTTP 404.",
        "app/queries.py",
        "update_project()",
        "Editing a project saves only that project.",
        "Edit on the Projects page",
        [
            "COALESCE(a, b) returns a, or b when a is NULL.",
            "Separate the column assignments in SET with commas.",
            "WHERE id = %(id)s limits the change to one row.",
        ],
        "uv run python scripts/check.py E08",
        "docs/exercises/E08-update.md",
        check=check_e08,
    ),
    Exercise(
        "E09",
        "Delete projects",
        "Delete exactly one project and answer 204, or 404 if it does not exist.",
        "DELETE FROM removes rows. Without WHERE, it removes every row in the table.",
        "app/queries.py",
        "delete_project()",
        "Deleting a project removes only that project.",
        "Delete on the Projects page",
        [
            "DELETE FROM table WHERE condition",
            "RETURNING id tells you whether a row was deleted.",
        ],
        "uv run python scripts/check.py E09",
        "docs/exercises/E09-delete.md",
        check=check_e09,
    ),
    Exercise(
        "E10",
        "Analytics",
        "Use aggregate functions to fill the dashboard.",
        "Aggregate functions such as COUNT and AVG turn many rows into one value. GROUP BY gives "
        "one result row per group.",
        "app/queries.py",
        "category_counts() and project_overview()",
        "The Overview tiles and the Analytics charts show numbers.",
        "Overview and Analytics",
        [
            "status_counts() is a complete example for one column.",
            "COUNT(*) FILTER (WHERE condition) counts only some rows.",
            "ROUND(value, 1) rounds to one decimal.",
        ],
        "uv run python scripts/check.py E10",
        "docs/exercises/E10-analytics.md",
        check=check_e10,
    ),
    Exercise(
        "E11",
        "Relationships",
        "Link projects to their student owners with a foreign key and JOIN them.",
        "A foreign key makes PostgreSQL refuse an owner_id that does not exist. INNER JOIN keeps "
        "only matched rows; LEFT JOIN keeps every row from the left table.",
        "sql/migrations/011_students.sql and app/queries.py",
        "owner_id, list_students() and projects_with_owners()",
        "The Students page lists students with their project counts.",
        "The Students page and owner names on Projects",
        [
            "REFERENCES other_table (column) creates a foreign key.",
            "ON DELETE SET NULL keeps the project when its owner is deleted.",
            "Students with zero projects need the JOIN that keeps unmatched rows.",
            "After editing the SQL file, run: uv run python scripts/setup.py",
        ],
        "uv run python scripts/check.py E11",
        "docs/exercises/E11-relationships.md",
        check=check_e11,
    ),
    Exercise(
        "E12",
        "JSONB metadata",
        "Store flexible metadata as JSONB and query inside it.",
        "JSONB stores JSON in a binary form that PostgreSQL can search and index. Keep fixed "
        "fields as columns and put the fields that vary in JSONB.",
        "sql/migrations/012_metadata.sql and app/queries.py",
        "metadata column and projects_by_technology()",
        "Technologies appear on projects, and the technology filter works.",
        "Technologies on Projects and Analytics",
        [
            "The type is JSONB; an empty object is written '{}'::jsonb.",
            "metadata -> 'technologies' returns the array as JSON.",
            "The ? operator asks: does this array contain this text?",
        ],
        "uv run python scripts/check.py E12",
        "docs/exercises/E12-jsonb.md",
        check=check_e12,
    ),
    Exercise(
        "E13",
        "Database comparison",
        "Start MongoDB or Redis in Docker and explore a different data model.",
        "Each database family fits a different data shape. Choose by access pattern, not fashion.",
        "playground/",
        "-",
        "MongoDB or Redis is running and you tried its demo.",
        "The Database Playground page",
        [
            "docker compose up -d mongodb",
            "uv run --group playground python playground/mongodb/demo.py",
            "Open playground/mongodb/README.md for the exercises.",
        ],
        "uv run python scripts/check.py E13",
        "docs/exercises/E13-comparison.md",
        kind="service",
        check=check_e13,
    ),
    Exercise(
        "E14",
        "Transactions",
        "Make several related changes succeed together or fail together.",
        "A transaction groups statements: COMMIT keeps all of them, ROLLBACK undoes all of them. "
        "This is the A (atomicity) in ACID.",
        "app/queries.py",
        "create_student_with_project()",
        "A failed project insert leaves no half-created student behind.",
        "Student with first project, on the Students page",
        [
            "database.transaction() is a context manager: use it with 'with'.",
            "Indent the three steps inside the with block.",
        ],
        "uv run python scripts/check.py E14",
        "docs/exercises/E14-transactions.md",
        optional=True,
        check=check_e14,
    ),
    Exercise(
        "E15",
        "Indexes and performance",
        "Measure a query with EXPLAIN ANALYZE before and after adding an index.",
        "Without an index, PostgreSQL reads every row (Seq Scan). A B-tree index lets it jump to "
        "matching rows, at the cost of disk space and slower writes.",
        "sql/migrations/015_indexes.sql",
        "CREATE INDEX",
        "The plan for a selective owner_id query changes from Seq Scan to an index scan.",
        "Faster lookups on projects_large",
        [
            "First run: uv run python scripts/seed.py --large",
            "CREATE INDEX name ON table (column)",
            "PostgreSQL may still choose a Seq Scan when a query returns many rows.",
        ],
        "uv run python scripts/check.py E15",
        "docs/exercises/E15-indexes.md",
        optional=True,
        check=check_e15,
    ),
    Exercise(
        "E16",
        "Containerize the backend",
        "Package the backend in a Docker image and run it next to PostgreSQL.",
        "A Dockerfile builds an image in layers. Inside the Compose network the backend reaches "
        "PostgreSQL at postgres:5432, not localhost.",
        "Dockerfile",
        "WORKDIR, COPY and USER instructions",
        "docker compose -f compose.yaml -f compose.app.yaml up -d --build app serves port 8001.",
        "CampusDB at http://127.0.0.1:8001",
        [
            "WORKDIR sets the folder for the instructions after it.",
            "Copy pyproject.toml and uv.lock before the code, so the dependency layer is cached.",
            "USER switches away from root for everything that follows.",
        ],
        "uv run python scripts/check.py E16",
        "docs/exercises/E16-containerize.md",
        kind="docker",
        optional=True,
        check=docker_check("E16"),
    ),
]


def find(exercise_id: str) -> Exercise | None:
    wanted = exercise_id.upper()
    return next((exercise for exercise in EXERCISES if exercise.id == wanted), None)


def verify(exercise: Exercise) -> dict:
    result = {"id": exercise.id, "status": "done", "message": ""}
    try:
        result["message"] = exercise.check() if exercise.check else "No automatic check."
    except ExerciseIncomplete as incomplete:
        if incomplete.exercise_id == exercise.id:
            result["status"] = "pending"
            where = (
                exercise.file
                if exercise.function == "-"
                else (f"{exercise.function} in {exercise.file}")
            )
            result["message"] = incomplete.detail or f"Not done yet. Complete the TODO in {where}."
            if exercise.kind == "docker":
                result["message"] = (
                    f"Not checked yet. In a terminal, run: {exercise.verify_command}"
                )
        else:
            result["status"] = "blocked"
            result["message"] = f"Finish {incomplete.exercise_id} first: this check needs it."
    except VerifyFailed as failure:
        result["status"] = "failed"
        result["message"] = str(failure)
    except psycopg.OperationalError as error:
        result["status"] = "blocked"
        result["message"] = connection_advice(error)
    except (errors.UndefinedTable, errors.UndefinedColumn) as error:
        result["status"] = "failed"
        result["message"] = (
            f"{error.diag.message_primary}. Finish the schema exercises and run: "
            "uv run python scripts/setup.py"
        )
    except psycopg.Error as error:
        result["status"] = "failed"
        result["message"] = f"PostgreSQL rejected a query: {error.diag.message_primary or error}"
    except Exception as error:  # noqa: BLE001
        result["status"] = "failed"
        result["message"] = f"{type(error).__name__}: {error}"
    return result


def database_error() -> str | None:
    """Tries one connection, so the progress page does not wait for every check to time out."""
    try:
        with connect():
            return None
    except psycopg.OperationalError as error:
        return connection_advice(error)


def progress() -> dict:
    unreachable = database_error()
    results = []
    for exercise in EXERCISES:
        if unreachable and exercise.kind == "database":
            result = {"id": exercise.id, "status": "blocked", "message": unreachable}
        else:
            result = verify(exercise)
        results.append({**exercise.public(), **result})
    core = [item for item in results if not item["optional"]]
    done = sum(1 for item in core if item["status"] == "done")
    return {
        "exercises": results,
        "core_done": done,
        "core_total": len(core),
        "percent": round(100 * done / len(core)),
    }
