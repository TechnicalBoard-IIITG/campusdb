import pytest
from psycopg import errors

from app import queries
from tests.conftest import insert_project, scalar

STUDENT = {"full_name": "New Student", "email": "new@campus.example", "branch": "CSE", "year": 1}


def test_e14_success_links_owner(students_db):
    result = queries.create_student_with_project(STUDENT, {"name": "First", "category": "Other"})
    assert result["project"]["owner_id"] == result["student"]["id"]


def test_e14_failure_leaves_nothing_behind(students_db):
    insert_project("Taken")
    with pytest.raises(errors.UniqueViolation):
        queries.create_student_with_project(STUDENT, {"name": "Taken", "category": "Other"})
    assert scalar("SELECT COUNT(*) FROM students") == 0, (
        "The project insert failed but the student was saved: use one transaction (E14)"
    )
