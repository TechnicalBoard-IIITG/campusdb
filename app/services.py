import json
import platform
import socket
import sys
from datetime import UTC, datetime

import psycopg

from app import queries
from app.config import ROOT, env_file_exists, get_settings
from app.database import ExerciseIncomplete, column_exists, connect, table_exists

PROGRESS_FILE = ROOT / ".workshop" / "progress.json"


def port_open(port: int, host: str = "127.0.0.1", timeout: float = 0.4) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def connection_advice(error: Exception) -> str:
    settings = get_settings()
    text = str(error)
    if "password authentication failed" in text:
        return (
            f"PostgreSQL rejected the login for user '{settings.db_user}'. Check DB_USER and "
            "DB_PASSWORD in .env. If you changed them after the first start, the database still "
            "has the old ones (see docs/troubleshooting.md)."
        )
    if "does not exist" in text:
        return (
            f"The database '{settings.db_name}' or the user '{settings.db_user}' does not exist. "
            "The init script runs only when the data volume is empty (see docs/troubleshooting.md)."
        )
    return (
        f"Nothing answers at {settings.db_host}:{settings.db_port}. Start PostgreSQL with "
        "'docker compose up -d postgres', then check 'docker compose ps'."
    )


def database_health() -> dict:
    settings = get_settings()
    target = settings.describe()
    try:
        queries.check_connection()
        return {"database": "connected", "target": target}
    except ExerciseIncomplete:
        try:
            with connect():
                pass
        except psycopg.OperationalError as error:
            return {
                "database": "unavailable",
                "target": target,
                "message": connection_advice(error),
            }
        return {
            "database": "unverified",
            "target": target,
            "exercise": "E03",
            "message": "PostgreSQL answers, but the health check query (E03) is not written yet.",
        }
    except psycopg.OperationalError as error:
        return {"database": "unavailable", "target": target, "message": connection_advice(error)}


def read_progress_file() -> dict:
    try:
        return json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def schema_status() -> dict:
    with connect() as conn:
        projects = table_exists(conn, "projects")
        students = table_exists(conn, "students")
        owner = projects and column_exists(conn, "projects", "owner_id")
        metadata = projects and column_exists(conn, "projects", "metadata")
        large = table_exists(conn, "projects_large")
        counts = {}
        for table, present in (
            ("projects", projects),
            ("students", students),
            ("projects_large", large),
        ):
            if present:
                counts[table] = conn.execute(f"SELECT COUNT(*) AS n FROM {table}").fetchone()["n"]
    return {
        "projects_table": projects,
        "students_table": students,
        "owner_column": owner,
        "metadata_column": metadata,
        "large_table": large,
        "row_counts": counts,
    }


def environment() -> dict:
    settings = get_settings()
    health = database_health()
    result = {
        "checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "python_ok": sys.version_info >= (3, 12),
        "env_file": env_file_exists(),
        "database": health,
        "schema": None,
        "services": [
            {"name": item["name"], "port": item["port"], "running": port_open(item["port"])}
            for item in playground()
            if item["id"] != "jsonb"
        ],
        "docker": read_progress_file().get("docker", {}),
    }
    if health["database"] != "unavailable":
        try:
            result["schema"] = schema_status()
        except psycopg.Error as error:
            result["schema"] = {"error": error.diag.message_primary or str(error)}
    result["services"].append(
        {
            "name": "pgAdmin",
            "port": settings.pgadmin_port,
            "running": port_open(settings.pgadmin_port),
        }
    )
    return result


def playground() -> list[dict]:
    s = get_settings()
    catalog = [
        {
            "id": "postgres",
            "name": "PostgreSQL",
            "family": "Relational",
            "port": s.postgres_port,
            "required": True,
            "description": (
                "Tables with rows and columns, linked by keys. SQL queries, constraints and "
                "transactions keep the data correct."
            ),
            "use_when": "Structured data with relationships and rules: accounts, orders, courses.",
            "avoid_when": "Each record has a completely different shape and nothing links them.",
            "example": "students\n id | full_name | branch\n  1 | Asha Rao  | CSE\n\n"
            "projects\n id | name             | owner_id\n  7 | Campus Navigator |        1",
            "start": "docker compose up -d postgres",
            "connect": f"docker compose exec postgres psql -U {s.db_user} -d {s.db_name}",
            "try": f"docker compose exec postgres psql -U {s.db_user} -d {s.db_name} "
            "-f /playground/postgres/demo.sql",
            "docs": "playground/postgres/README.md",
        },
        {
            "id": "mongodb",
            "name": "MongoDB",
            "family": "Document",
            "port": s.mongo_port,
            "required": False,
            "description": (
                "Collections of documents. A document is stored as BSON and can hold nested "
                "objects and arrays, so one read returns a whole record."
            ),
            "use_when": "Records that vary in shape and are read whole: catalogs, content, profiles.",
            "avoid_when": "Many links between records and strict rules that must always hold.",
            "example": '{\n  "name": "Alice",\n  "branch": "CSE",\n  "skills": ["Python", "C++"],\n'
            '  "projects": [\n    {"name": "Search Engine", "status": "Completed"}\n  ]\n}',
            "start": "docker compose up -d mongodb",
            "connect": f"docker compose exec mongodb mongosh -u {s.mongo_user} -p "
            "--authenticationDatabase admin campus",
            "try": "uv run --group playground python playground/mongodb/demo.py",
            "docs": "playground/mongodb/README.md",
        },
        {
            "id": "redis",
            "name": "Redis",
            "family": "Key-value",
            "port": s.redis_port,
            "required": False,
            "description": (
                "Keys that point to values, kept in memory for speed. Values can be strings, "
                "counters, hashes and lists, and keys can expire on their own."
            ),
            "use_when": "Caches, sessions, counters, rate limits, short-lived codes.",
            "avoid_when": "Complex queries across many records, or data too large for memory.",
            "example": 'SET session:abc "asha" EX 1800\nINCR project:7:views\n'
            'HSET project:7 name "Campus Navigator" status "In Progress"',
            "start": "docker compose up -d redis",
            "connect": "docker compose exec redis redis-cli",
            "try": "uv run --group playground python playground/redis/demo.py",
            "docs": "playground/redis/README.md",
        },
        {
            "id": "neo4j",
            "name": "Neo4j",
            "family": "Graph",
            "port": s.neo4j_http_port,
            "required": False,
            "description": (
                "Nodes joined by named relationships. Queries follow the relationships, "
                "which suits questions about paths and connections."
            ),
            "use_when": "Highly connected data: friends of friends, recommendations, networks.",
            "avoid_when": "Simple lists and totals, where one or two joins in SQL are enough.",
            "example": '(:Student {name: "Asha"})-[:WORKS_ON]->(:Project {name: "Campus Navigator"})\n'
            '(:Student {name: "Asha"})-[:KNOWS]->(:Technology {name: "Python"})',
            "start": "docker compose up -d neo4j",
            "connect": f"Browser: http://127.0.0.1:{s.neo4j_http_port}  (user neo4j)",
            "try": "uv run --group playground python playground/neo4j/demo.py",
            "docs": "playground/neo4j/README.md",
        },
        {
            "id": "qdrant",
            "name": "Qdrant",
            "family": "Vector",
            "port": s.qdrant_port,
            "required": False,
            "description": (
                "Stores vectors (lists of numbers) with a payload, and finds the vectors "
                "closest to a query vector. Used for similarity search."
            ),
            "use_when": "Semantic search and recommendations over embeddings.",
            "avoid_when": "Exact lookups and totals: a normal database does these better.",
            "example": '{\n  "id": 7,\n  "vector": [0.9, 0.1, 0.2],\n'
            '  "payload": {"name": "Handwriting Recognizer", "status": "Completed"}\n}',
            "start": "docker compose up -d qdrant",
            "connect": f"Dashboard: http://127.0.0.1:{s.qdrant_port}/dashboard  (needs the API key)",
            "try": "uv run --group playground python playground/qdrant/demo.py",
            "docs": "playground/qdrant/README.md",
        },
        {
            "id": "jsonb",
            "name": "PostgreSQL JSONB",
            "family": "Relational + document",
            "port": s.postgres_port,
            "required": True,
            "description": (
                "Normal columns for the fields every row has, plus a JSONB column for the "
                "fields that vary. One database, both styles."
            ),
            "use_when": "Mostly structured data with a few flexible attributes.",
            "avoid_when": "Fields every row has: give those real columns with types and constraints.",
            "example": "name     | Campus Navigator\nstatus   | In Progress\n"
            'metadata | {"technologies": ["Python", "PostgreSQL"], "tags": ["Maps"]}',
            "start": "docker compose up -d postgres",
            "connect": f"docker compose exec postgres psql -U {s.db_user} -d {s.db_name}",
            "try": f"docker compose exec postgres psql -U {s.db_user} -d {s.db_name} "
            "-f /playground/jsonb/demo.sql",
            "docs": "playground/jsonb/README.md",
        },
    ]
    for item in catalog:
        item["running"] = port_open(item["port"])
    return catalog
