"""Neo4j demo: load a small graph, then follow relationships with Cypher.

docker compose up -d neo4j      (wait about 30 seconds the first time)
uv run --group playground python playground/neo4j/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _settings import need, settings  # noqa: E402
from neo4j import GraphDatabase  # noqa: E402
from neo4j.exceptions import Neo4jError, ServiceUnavailable  # noqa: E402

QUESTIONS = [
    (
        "1. Who works on Campus Navigator?",
        "MATCH (s:Student)-[:WORKS_ON]->(:Project {name: 'Campus Navigator'}) "
        "RETURN s.name AS student ORDER BY student",
    ),
    (
        "2. Who has worked with Asha (shares a project with her)?",
        "MATCH (:Student {name: 'Asha Rao'})-[:WORKS_ON]->(p)<-[:WORKS_ON]-(other:Student) "
        "RETURN DISTINCT other.name AS student, p.name AS project ORDER BY student",
    ),
    (
        "3. Two steps away: who has worked with someone who knows Rust?",
        "MATCH (s:Student)-[:WORKS_ON]->()<-[:WORKS_ON]-(peer:Student)-[:KNOWS]->(:Technology {name: 'Rust'}) "
        "WHERE s <> peer RETURN DISTINCT s.name AS student, peer.name AS via ORDER BY student",
    ),
    (
        "4. Recommend projects to Divya that use a technology she knows",
        "MATCH (d:Student {name: 'Divya Menon'})-[:KNOWS]->(t)<-[:USES]-(p:Project) "
        "WHERE NOT (d)-[:WORKS_ON]->(p) RETURN p.name AS project, t.name AS because ORDER BY project",
    ),
]


def main() -> None:
    auth = ("neo4j", need(settings.neo4j_password, "NEO4J_PASSWORD"))
    uri = f"bolt://127.0.0.1:{settings.neo4j_bolt_port}"
    with GraphDatabase.driver(uri, auth=auth) as driver:
        driver.verify_connectivity()
        seed = (
            (Path(__file__).parent / "seed.cypher").read_text(encoding="utf-8").strip().rstrip(";")
        )
        driver.execute_query(seed)
        print("Loaded seed.cypher\n")
        for title, cypher in QUESTIONS:
            print(title)
            records, _, _ = driver.execute_query(cypher)
            for record in records:
                print("  ", dict(record))
            print()


if __name__ == "__main__":
    try:
        main()
    except (ServiceUnavailable, OSError) as error:
        raise SystemExit(
            f"Cannot reach Neo4j: {error}\nStart it and wait: docker compose up -d neo4j"
        ) from None
    except Neo4jError as error:
        raise SystemExit(f"Neo4j error: {error}") from None
