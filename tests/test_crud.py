from app import queries
from tests.conftest import insert_project, scalar


def test_e05_create_returns_the_new_row(projects_db):
    row = queries.create_project("Campus Navigator", "Maps", "Web Development", "In Progress")
    assert row["id"] >= 1
    assert (row["name"], row["description"], row["category"], row["status"]) == (
        "Campus Navigator",
        "Maps",
        "Web Development",
        "In Progress",
    )
    assert scalar("SELECT COUNT(*) FROM projects") == 1


def test_e05_values_are_parameters_not_sql(projects_db):
    name = "Robert'); DROP TABLE projects; --"
    row = queries.create_project(name, "", "Other", "Planned")
    assert row["name"] == name
    assert scalar("SELECT COUNT(*) FROM projects") == 1


def test_e06_newest_first_and_limit(projects_db):
    insert_project("Old", created_at="2025-01-01")
    insert_project("New", created_at="2025-03-01")
    insert_project("Middle", created_at="2025-02-01")
    assert [p["name"] for p in queries.list_projects()] == ["New", "Middle", "Old"]
    assert len(queries.list_projects(2)) == 2


def test_e06_empty_table(projects_db):
    assert queries.list_projects() == []


def test_e08_partial_update_changes_one_row(projects_db):
    target = insert_project("Target", "Systems", "Planned", "keep")
    other = insert_project("Other", "Systems", "Planned")
    row = queries.update_project(target["id"], {"status": "Completed"})
    assert row["status"] == "Completed"
    assert row["description"] == "keep" and row["category"] == "Systems"
    assert queries.get_project(other["id"])["status"] == "Planned"


def test_e08_unknown_id_returns_none(projects_db):
    assert queries.update_project(424242, {"status": "Completed"}) is None


def test_e09_delete_one(projects_db):
    target = insert_project("Delete me")
    insert_project("Keep me")
    assert queries.delete_project(target["id"]) is True
    assert scalar("SELECT COUNT(*) FROM projects") == 1
    assert queries.delete_project(target["id"]) is False
