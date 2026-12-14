# Types of databases

No database is best at everything. Choose by the shape of the data and the questions you ask.

| Family | Stores | Strong at | Weak at | Examples | In this workshop |
|---|---|---|---|---|---|
| Relational | tables, rows, keys | rules, joins, transactions, ad-hoc questions | very uneven record shapes | PostgreSQL, MySQL, SQLite | PostgreSQL |
| Document | JSON-like documents | records read and written whole, changing shapes | many-to-many links, cross-record rules | MongoDB, Couchbase | MongoDB, and JSONB in PostgreSQL |
| Key-value | key -> value | very fast lookups, expiry | queries by anything but the key | Redis, Valkey, DynamoDB | Redis |
| Graph | nodes and relationships | paths, "friends of friends", recommendations | big totals and reports | Neo4j | Neo4j |
| Vector | vectors plus a payload | similarity search, AI retrieval | exact questions, totals | Qdrant, pgvector, Milvus | Qdrant |
| Column / analytics | columns stored together | totals over billions of rows | many small updates | ClickHouse, DuckDB, BigQuery | not covered |
| Time series | values over time | metrics, sensors | general app data | TimescaleDB, InfluxDB | not covered |

## The same data, five ways

"Asha owns Campus Navigator, which uses Python."

**Relational**
```
students(id=4, full_name='Asha Rao')   projects(id=1, name='Campus Navigator', owner_id=4, metadata={"technologies":["Python"]})
```

**Document**
```json
{"name": "Asha Rao", "projects": [{"name": "Campus Navigator", "technologies": ["Python"]}]}
```

**Key-value**
```
HSET project:1 name "Campus Navigator" owner "Asha Rao"
```

**Graph**
```
(:Student {name:"Asha Rao"})-[:WORKS_ON]->(:Project {name:"Campus Navigator"})-[:USES]->(:Technology {name:"Python"})
```

**Vector**
```
id=1  vector=[0.9, 0.1, 0.3]  payload={"name": "Campus Navigator"}
```

## How to choose

1. Start with a relational database unless you have a clear reason not to. It handles most apps well,
   and PostgreSQL covers documents (JSONB), full-text search and, with extensions, vectors.
2. Add a specialised database when one access pattern dominates and the relational one struggles:
   a cache in front of slow queries, a graph for deep relationship queries, a vector index for similarity.
3. Every extra database is one more thing to run, back up, secure and keep consistent.

## Questions

- A campus app shows "students who worked with someone who worked with you". Which family?
- A login service must check a session token in under a millisecond. Which family?
- The exam office needs exact grade totals that are never wrong. Which family?
