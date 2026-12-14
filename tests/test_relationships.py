import pytest
from psycopg import errors

from app import queries
from app.database import connect
from tests.conftest import insert_project, insert_student, scalar


def test_e11_owner_must_exist(students_db):
    with pytest.raises(errors.ForeignKeyViolation), connect() as conn:
        conn.execute(
            "INSERT INTO projects (name, category, owner_id) VALUES ('Orphan', 'Other', 999)"
        )


def test_e11_deleting_a_student_keeps_projects(students_db):
    student = insert_student("Asha Rao")
    project = insert_project("Campus Navigator")
    queries.assign_owner(project["id"], student["id"])
    with connect() as conn:
        conn.execute("DELETE FROM students WHERE id = %s", (student["id"],))
    assert queries.get_project(project["id"])["owner_id"] is None


def test_e11_left_join_keeps_students_without_projects(students_db):
    busy = insert_student("Busy Student")
    insert_student("Free Student")
    project = insert_project("Something")
    queries.assign_owner(project["id"], busy["id"])
    counts = {s["full_name"]: s["project_count"] for s in queries.list_students()}
    assert counts == {"Busy Student": 1, "Free Student": 0}


def test_e11_inner_join_drops_projects_without_owner(students_db):
    owner = insert_student("Owner")
    owned = insert_project("Owned")
    insert_project("Unowned")
    queries.assign_owner(owned["id"], owner["id"])
    rows = queries.projects_with_owners()
    assert [(r["name"], r["owner_name"]) for r in rows] == [("Owned", "Owner")]
    assert scalar("SELECT COUNT(*) FROM projects") == 2
