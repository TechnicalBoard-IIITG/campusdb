from decimal import Decimal

from app import queries
from tests.conftest import insert_project


def setup_projects():
    for i, (category, status) in enumerate(
        [
            ("Systems", "Completed"),
            ("Systems", "Planned"),
            ("Systems", "In Progress"),
            ("Cybersecurity", "Completed"),
            ("Other", "Planned"),
            ("Other", "Planned"),
        ]
    ):
        insert_project(f"P{i}", category, status)


def test_e10_category_counts(projects_db):
    setup_projects()
    rows = queries.category_counts()
    assert rows[0] == {"category": "Systems", "total": 3}
    assert {r["category"]: r["total"] for r in rows} == {
        "Systems": 3,
        "Other": 2,
        "Cybersecurity": 1,
    }


def test_e10_overview(projects_db):
    setup_projects()
    overview = queries.project_overview()
    assert overview["total"] == 6
    assert overview["completed"] == 2
    assert Decimal(str(overview["completion_rate"])) == Decimal("33.3")


def test_status_counts_is_given(projects_db):
    setup_projects()
    assert {r["status"]: r["total"] for r in queries.status_counts()} == {
        "Planned": 3,
        "Completed": 2,
        "In Progress": 1,
    }
