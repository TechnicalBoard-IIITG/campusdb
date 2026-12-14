import psycopg
import pytest
from psycopg import errors

from app.database import connect
from tests.conftest import insert_project


def test_defaults(projects_db):
    row = insert_project("Default test", "Systems")
    assert row["status"] == "Planned"
    assert row["description"] == ""
    assert row["id"] >= 1
    assert row["created_at"] is not None


def test_ids_are_generated(projects_db):
    first = insert_project("First", "Systems")
    second = insert_project("Second", "Systems")
    assert second["id"] > first["id"]


@pytest.mark.parametrize(
    ("sql", "params", "error"),
    [
        (
            "INSERT INTO projects (name, category) VALUES (NULL, 'Other')",
            None,
            errors.NotNullViolation,
        ),
        (
            "INSERT INTO projects (name, category) VALUES ('No category', NULL)",
            None,
            errors.NotNullViolation,
        ),
        (
            "INSERT INTO projects (name, category) VALUES ('Bad', 'Cooking')",
            None,
            errors.CheckViolation,
        ),
        (
            "INSERT INTO projects (name, category, status) VALUES ('Bad', 'Other', 'Done')",
            None,
            errors.CheckViolation,
        ),
        (
            "INSERT INTO projects (name, category, status) VALUES ('Null status', 'Other', NULL)",
            None,
            errors.NotNullViolation,
        ),
    ],
)
def test_invalid_rows_are_rejected(projects_db, sql, params, error):
    with pytest.raises(error), connect() as conn:
        conn.execute(sql, params)


def test_names_are_unique(projects_db):
    insert_project("Same name")
    with pytest.raises(errors.UniqueViolation):
        insert_project("Same name")


def test_every_category_and_status_is_accepted(projects_db):
    from app.schemas import CATEGORIES, STATUSES

    for i, category in enumerate(CATEGORIES):
        for status in STATUSES:
            insert_project(f"{i} {category} {status}", category, status)


def test_identity_cannot_be_set_by_hand(projects_db):
    with pytest.raises(psycopg.Error), connect() as conn:
        conn.execute("INSERT INTO projects (id, name, category) VALUES (999, 'Manual id', 'Other')")
