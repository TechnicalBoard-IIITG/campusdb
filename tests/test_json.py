from app import queries
from tests.conftest import insert_project


def test_e12_default_is_empty_object(metadata_db):
    assert insert_project("Plain")["metadata"] == {}


def test_e12_filter_by_technology(metadata_db):
    rust = insert_project("Rust thing")
    go = insert_project("Go thing")
    queries.set_metadata(rust["id"], {"technologies": ["Rust", "Linux"]})
    queries.set_metadata(go["id"], {"technologies": ["Go"], "tags": ["Rust"]})
    assert [p["name"] for p in queries.projects_by_technology("Rust")] == ["Rust thing"]
    assert queries.projects_by_technology("COBOL") == []


def test_top_technologies(metadata_db):
    a = insert_project("A")
    b = insert_project("B")
    queries.set_metadata(a["id"], {"technologies": ["Python", "Docker"]})
    queries.set_metadata(b["id"], {"technologies": ["Python"]})
    assert queries.top_technologies()[0] == {"technology": "Python", "total": 2}
