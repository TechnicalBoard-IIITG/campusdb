import re
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row

from app.config import ROOT, get_settings

SQL_DIR = ROOT / "sql"
SCHEMA_FILES = [
    ("E04", SQL_DIR / "schema.sql"),
    ("E11", SQL_DIR / "migrations" / "011_students.sql"),
    ("E12", SQL_DIR / "migrations" / "012_metadata.sql"),
    ("E15", SQL_DIR / "migrations" / "015_indexes.sql"),
]


class ExerciseIncomplete(Exception):
    def __init__(self, exercise_id: str, detail: str = ""):
        self.exercise_id = exercise_id
        self.detail = detail
        super().__init__(f"Exercise {exercise_id} is not complete yet. {detail}".strip())


def todo(exercise_id: str) -> Any:
    raise ExerciseIncomplete(exercise_id)


_use_test_database = False
_active: ContextVar[psycopg.Connection | None] = ContextVar("active", default=None)
_in_transaction: ContextVar[bool] = ContextVar("in_transaction", default=False)


def use_test_database(enabled: bool = True) -> None:
    global _use_test_database
    _use_test_database = enabled


def connect() -> psycopg.Connection:
    return psycopg.connect(get_settings().conninfo(test=_use_test_database), row_factory=dict_row)


@contextmanager
def connection() -> Iterator[psycopg.Connection]:
    active = _active.get()
    if active is None:
        with connect() as conn:
            yield conn
    elif _in_transaction.get():
        yield active
    else:
        with active.transaction():
            yield active


@contextmanager
def transaction() -> Iterator[None]:
    active = _active.get()
    if active is not None:
        token = _in_transaction.set(True)
        try:
            with active.transaction():
                yield
        finally:
            _in_transaction.reset(token)
        return
    with connect() as conn:
        active_token = _active.set(conn)
        transaction_token = _in_transaction.set(True)
        try:
            yield
        finally:
            _in_transaction.reset(transaction_token)
            _active.reset(active_token)


@contextmanager
def sandbox() -> Iterator[psycopg.Connection]:
    with connect() as conn:
        conn.execute("SELECT 1")
        token = _active.set(conn)
        try:
            yield conn
        finally:
            _active.reset(token)
            conn.rollback()


def sql_is_incomplete(query: str) -> bool:
    if "TODO" in query:
        return True
    return not re.sub(r"--[^\n]*", "", query).strip()


def _check(query: str, exercise: str | None) -> None:
    if exercise and sql_is_incomplete(query):
        raise ExerciseIncomplete(exercise)


def fetch_one(query: str, params: Any = None, *, exercise: str | None = None) -> dict | None:
    _check(query, exercise)
    with connection() as conn:
        return conn.execute(query, params).fetchone()


def fetch_all(query: str, params: Any = None, *, exercise: str | None = None) -> list[dict]:
    _check(query, exercise)
    with connection() as conn:
        return conn.execute(query, params).fetchall()


def execute(query: str, params: Any = None, *, exercise: str | None = None) -> int:
    _check(query, exercise)
    with connection() as conn:
        return conn.execute(query, params).rowcount


@dataclass
class SchemaResult:
    exercise: str
    file: str
    status: str
    message: str = ""


def apply_schema(conn: psycopg.Connection) -> list[SchemaResult]:
    results = []
    for exercise, path in SCHEMA_FILES:
        relative = path.relative_to(ROOT).as_posix()
        sql = path.read_text(encoding="utf-8")
        if sql_is_incomplete(sql):
            results.append(SchemaResult(exercise, relative, "pending", "TODO lines remain"))
            continue
        try:
            with conn.transaction():
                conn.execute(sql)
            results.append(SchemaResult(exercise, relative, "applied"))
        except psycopg.Error as error:
            message = error.diag.message_primary or str(error)
            results.append(SchemaResult(exercise, relative, "error", message))
    return results


def table_exists(conn: psycopg.Connection, table: str) -> bool:
    row = conn.execute("SELECT to_regclass(%s) IS NOT NULL AS found", (table,)).fetchone()
    return bool(row and row["found"])


def column_exists(conn: psycopg.Connection, table: str, column: str) -> bool:
    row = conn.execute(
        """
        SELECT EXISTS (
            SELECT 1 FROM information_schema.columns
            WHERE table_schema = current_schema() AND table_name = %s AND column_name = %s
        ) AS found
        """,
        (table, column),
    ).fetchone()
    return bool(row and row["found"])


def read_sql(path: Path) -> str:
    return path.read_text(encoding="utf-8")
