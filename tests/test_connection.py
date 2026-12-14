from app import queries


def test_e03_health_query_returns_a_row(schema):
    assert queries.check_connection() is not None


def test_server_version_is_postgresql(schema):
    assert "PostgreSQL" in queries.server_version()
