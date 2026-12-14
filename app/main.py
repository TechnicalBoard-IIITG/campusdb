import logging

import psycopg
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from psycopg import errors

from app import exercises
from app.config import ROOT
from app.database import ExerciseIncomplete
from app.routes import router
from app.services import connection_advice

log = logging.getLogger("campusdb")

app = FastAPI(
    title="CampusDB",
    version="1.0.0",
    description="A student project tracker for learning databases, Docker and backends.",
)
app.include_router(router)


def problem(status: int, error: str, message: str, **extra) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": error, "message": message, **extra})


@app.exception_handler(ExerciseIncomplete)
def exercise_incomplete(request: Request, error: ExerciseIncomplete) -> JSONResponse:
    exercise = exercises.find(error.exercise_id)
    return problem(
        501,
        "exercise_incomplete",
        error.detail or f"This feature needs exercise {error.exercise_id}.",
        exercise=error.exercise_id,
        title=exercise.title if exercise else "",
        file=exercise.file if exercise else "",
        function=exercise.function if exercise else "",
        docs=exercise.docs if exercise else "",
    )


@app.exception_handler(psycopg.OperationalError)
def database_unavailable(request: Request, error: psycopg.OperationalError) -> JSONResponse:
    return problem(503, "database_unavailable", connection_advice(error))


@app.exception_handler(errors.UndefinedTable)
@app.exception_handler(errors.UndefinedColumn)
def schema_missing(request: Request, error: psycopg.Error) -> JSONResponse:
    return problem(
        503,
        "schema_missing",
        f"{error.diag.message_primary}. Finish the schema exercises (E04, E11, E12), then run: "
        "uv run python scripts/setup.py",
    )


@app.exception_handler(errors.UniqueViolation)
def duplicate(request: Request, error: psycopg.Error) -> JSONResponse:
    return problem(409, "duplicate", error.diag.message_detail or "This value already exists.")


@app.exception_handler(errors.CheckViolation)
@app.exception_handler(errors.NotNullViolation)
@app.exception_handler(errors.ForeignKeyViolation)
def rejected(request: Request, error: psycopg.Error) -> JSONResponse:
    message = error.diag.message_primary or "The database rejected this value."
    if error.diag.message_detail:
        message = f"{message}. {error.diag.message_detail}"
    return problem(422, "constraint_violation", message, constraint=error.diag.constraint_name)


@app.exception_handler(psycopg.Error)
def sql_error(request: Request, error: psycopg.Error) -> JSONResponse:
    log.warning("SQL error on %s %s: %s", request.method, request.url.path, error)
    return problem(
        500,
        "sql_error",
        f"PostgreSQL rejected the query: {error.diag.message_primary or type(error).__name__}. "
        "Check the SQL of the exercise you changed last.",
    )


app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="frontend")
