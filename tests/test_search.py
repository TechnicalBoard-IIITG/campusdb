from app import queries
from tests.conftest import insert_project


def names(rows):
    return {row["name"] for row in rows}


def setup_projects():
    insert_project("Robot Arm", "Systems", "Planned", "servo control")
    insert_project("robot vision", "Machine Learning", "Completed")
    insert_project("Garden sensor", "Other", "Planned", "a ROBOT-free garden")
    insert_project("Weather app", "Mobile Development", "Planned")


def test_e07_text_ignores_case_and_matches_descriptions(projects_db):
    setup_projects()
    assert names(queries.search_projects("ROBOT", None, None)) == {
        "Robot Arm",
        "robot vision",
        "Garden sensor",
    }


def test_e07_filters(projects_db):
    setup_projects()
    assert names(queries.search_projects("robot", "Systems", None)) == {"Robot Arm"}
    assert names(queries.search_projects("robot", None, "Completed")) == {"robot vision"}
    assert names(queries.search_projects(None, "Mobile Development", None)) == {"Weather app"}
    assert names(queries.search_projects(None, None, None)) == {
        "Robot Arm",
        "robot vision",
        "Garden sensor",
        "Weather app",
    }


def test_e07_limit(projects_db):
    setup_projects()
    assert len(queries.search_projects("robot", None, None, limit=1)) == 1


def test_e07_search_text_is_a_parameter(projects_db):
    setup_projects()
    assert queries.search_projects("'; DROP TABLE projects; --", None, None) == []
