# Neo4j: graph database

A graph database stores **nodes** (things) and **relationships** (named links between them).
Both can have properties. Queries in the Cypher language describe a pattern of nodes and arrows,
and Neo4j follows the links directly instead of joining tables.

**Use it for:** data where the connections are the point: friends of friends, recommendations,
dependencies between courses, network paths.
**Think twice when:** you mostly need lists, totals and simple filters. One or two SQL joins
are simpler to run and to host.

Neo4j needs about 1 GB of memory. Stop it when you are done: `docker compose stop neo4j`.

## Try it

```
docker compose up -d neo4j
uv run --group playground python playground/neo4j/demo.py
```

The demo loads [seed.cypher](seed.cypher) (students, projects, technologies) and asks
questions that follow the relationships.

You can also open the Neo4j Browser at http://127.0.0.1:7474 (user `neo4j`,
password NEO4J_PASSWORD from .env) and paste Cypher, for example:

```
MATCH (s:Student)-[:WORKS_ON]->(p:Project)<-[:WORKS_ON]-(other:Student)
RETURN s, p, other
```

## Questions to answer

1. Write the "who has worked with someone who knows Rust?" question in SQL.
   How many joins do you need?
2. When would a recommendation from a graph be wrong or unfair?
