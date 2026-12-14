from typing import Any

from psycopg.types.json import Jsonb

from app.database import fetch_all, fetch_one, transaction

# ---------------------------------------------------------------------------
# A worked example. Read it before you start the exercises:
# a parameterized query, with %s where the value goes. Psycopg sends the value
# separately from the SQL text, so user input can never change the query.
# ---------------------------------------------------------------------------


def get_project(project_id: int) -> dict | None:
    query = "SELECT * FROM projects WHERE id = %s"
    return fetch_one(query, (project_id,))


def server_version() -> str:
    row = fetch_one("SELECT version() AS version")
    return row["version"] if row else "unknown"


# ---------------------------------------------------------------------------
# E03: database connection
# ---------------------------------------------------------------------------


def check_connection() -> dict | None:
    query = """
        -- TODO E03: Write the simplest SQL query that returns one row.
    """
    return fetch_one(query, exercise="E03")


# ---------------------------------------------------------------------------
# E05: create a project
# ---------------------------------------------------------------------------


def create_project(name: str, description: str, category: str, status: str) -> dict:
    query = """
        -- TODO E05: Insert a new project into the projects table.
        -- Use one %s placeholder per value, in this order: name, description, category, status.
        -- End with a clause that returns the whole new row, including its new id.
    """
    return fetch_one(query, (name, description, category, status), exercise="E05")


# ---------------------------------------------------------------------------
# E06: read projects
# ---------------------------------------------------------------------------


def list_projects(limit: int = 200) -> list[dict]:
    query = """
        -- TODO E06: Return every column of the projects, newest first
        -- (by created_at, then by id). Keep the LIMIT line.
        LIMIT %s
    """
    return fetch_all(query, (limit,), exercise="E06")


# ---------------------------------------------------------------------------
# E07: search and filter
# ---------------------------------------------------------------------------


def search_projects(
    text: str | None, category: str | None, status: str | None, limit: int = 200
) -> list[dict]:
    params = {
        "pattern": f"%{text or ''}%",
        "category": category,
        "status": status,
        "limit": limit,
    }
    query = """
        SELECT *
        FROM projects
        WHERE (name ILIKE %(pattern)s OR description ILIKE %(pattern)s)
        -- TODO E07: Add two optional filters with AND. When %(category)s is NULL, keep
        -- every category; otherwise keep only that category. Do the same for status.
        -- Write the NULL test as %(category)s::text IS NULL so PostgreSQL knows its type.
        -- TODO E07: Sort newest first (created_at, then id) and keep at most %(limit)s rows.
    """
    return fetch_all(query, params, exercise="E07")


# ---------------------------------------------------------------------------
# E08: update a project (partial update)
# ---------------------------------------------------------------------------


def update_project(project_id: int, changes: dict[str, Any]) -> dict | None:
    params = {
        "id": project_id,
        "name": changes.get("name"),
        "description": changes.get("description"),
        "category": changes.get("category"),
        "status": changes.get("status"),
    }
    query = """
        UPDATE projects
        SET name = COALESCE(%(name)s, name)
        -- TODO E08: Set description, category and status the same way.
        -- COALESCE keeps the old value when the new one is NULL (not sent).
        -- TODO E08: Change only the project whose id is %(id)s.
        -- Without this condition, EVERY project would change.
        RETURNING *
    """
    return fetch_one(query, params, exercise="E08")


# ---------------------------------------------------------------------------
# E09: delete a project
# ---------------------------------------------------------------------------


def delete_project(project_id: int) -> bool:
    query = """
        -- TODO E09: Delete only the project whose id is %s, and return its id.
        -- Think before you run it: what would DELETE FROM projects do on its own?
    """
    return fetch_one(query, (project_id,), exercise="E09") is not None


# ---------------------------------------------------------------------------
# E10: analytics
# ---------------------------------------------------------------------------


def status_counts() -> list[dict]:
    query = """
        SELECT status, COUNT(*) AS total
        FROM projects
        GROUP BY status
        ORDER BY total DESC, status
    """
    return fetch_all(query)


def category_counts() -> list[dict]:
    query = """
        -- TODO E10: Count the projects in each category.
        -- Return two columns named category and total, biggest total first.
        -- status_counts() above does the same for status.
    """
    return fetch_all(query, exercise="E10")


def project_overview() -> dict:
    query = """
        -- TODO E10: Return one row with three columns:
        --   total            the number of projects
        --   completed        the number of projects whose status is 'Completed'
        --   completion_rate  the percentage of completed projects, rounded to 1 decimal.
        -- Hint: (status = 'Completed')::int is 1 or 0, and AVG of 1s and 0s is a fraction.
    """
    return fetch_one(query, exercise="E10")


# ---------------------------------------------------------------------------
# E11: relationships
# ---------------------------------------------------------------------------


def list_students() -> list[dict]:
    query = """
        SELECT s.id, s.full_name, s.email, s.branch, s.year,
               COUNT(p.id) AS project_count
        FROM students s
        -- TODO E11: Join the projects each student owns. Students with no projects
        -- must still appear, with project_count 0. Which JOIN keeps them?
        GROUP BY s.id
        ORDER BY s.full_name
    """
    return fetch_all(query, exercise="E11")


def projects_with_owners() -> list[dict]:
    query = """
        -- TODO E11: Return only projects that have an owner, with these columns:
        --   p.id, p.name, p.status, s.id AS owner_id, s.full_name AS owner_name
        -- Join projects p to students s, and sort by owner name, then project name.
    """
    return fetch_all(query, exercise="E11")


# ---------------------------------------------------------------------------
# E12: JSONB metadata
# ---------------------------------------------------------------------------


def projects_by_technology(technology: str) -> list[dict]:
    query = """
        SELECT id, name, category, status, metadata
        FROM projects
        -- TODO E12: Keep only projects whose metadata "technologies" array contains
        -- the text in %s. Use the -> operator to reach the array, then ? to test it.
        ORDER BY name
    """
    return fetch_all(query, (technology,), exercise="E12")


def top_technologies(limit: int = 10) -> list[dict]:
    query = """
        SELECT technology, COUNT(*) AS total
        FROM projects,
             jsonb_array_elements_text(metadata -> 'technologies') AS technology
        GROUP BY technology
        ORDER BY total DESC, technology
        LIMIT %s
    """
    return fetch_all(query, (limit,))


# ---------------------------------------------------------------------------
# E14: transactions
# ---------------------------------------------------------------------------


def create_student_with_project(student: dict, project: dict) -> dict:
    # TODO E14: These three steps must succeed together or fail together.
    # Right now, if the project name is taken, the student is still created.
    # Put the three steps inside one transaction (see database.transaction()).
    new_student = create_student(**student)
    new_project = create_project(
        project["name"], project.get("description", ""), project["category"], "Planned"
    )
    new_project = assign_owner(new_project["id"], new_student["id"])
    return {"student": new_student, "project": new_project}


# ---------------------------------------------------------------------------
# Provided queries used by the app. You do not need to change these.
# ---------------------------------------------------------------------------


def create_student(full_name: str, email: str, branch: str, year: int) -> dict:
    query = """
        INSERT INTO students (full_name, email, branch, year)
        VALUES (%s, %s, %s, %s)
        RETURNING *
    """
    return fetch_one(query, (full_name, email, branch, year))


def assign_owner(project_id: int, owner_id: int | None) -> dict | None:
    query = "UPDATE projects SET owner_id = %s WHERE id = %s RETURNING *"
    return fetch_one(query, (owner_id, project_id))


def set_metadata(project_id: int, metadata: dict) -> dict | None:
    query = "UPDATE projects SET metadata = %s WHERE id = %s RETURNING *"
    return fetch_one(query, (Jsonb(metadata), project_id))


def count_rows(table: str) -> int:
    if table not in {"projects", "students", "projects_large"}:
        raise ValueError(f"Unknown table: {table}")
    row = fetch_one(f"SELECT COUNT(*) AS total FROM {table}")
    return row["total"] if row else 0
