# Database Playground

PostgreSQL is the only database the CampusDB app needs. The other databases here are
optional: start one when you want to see a different data model (exercise E13).

| Folder | Family | Start it | Try it |
|---|---|---|---|
| [postgres](postgres/README.md) | Relational | `docker compose up -d postgres` | `docker compose exec postgres psql -U campus_app -d campusdb -f /playground/postgres/demo.sql` |
| [jsonb](jsonb/README.md) | Documents inside PostgreSQL | (same PostgreSQL) | `docker compose exec postgres psql -U campus_app -d campusdb -f /playground/jsonb/demo.sql` |
| [mongodb](mongodb/README.md) | Document | `docker compose up -d mongodb` | `uv run --group playground python playground/mongodb/demo.py` |
| [redis](redis/README.md) | Key-value | `docker compose up -d redis` | `uv run --group playground python playground/redis/demo.py` |
| [neo4j](neo4j/README.md) | Graph | `docker compose up -d neo4j` | `uv run --group playground python playground/neo4j/demo.py` |
| [qdrant](qdrant/README.md) | Vector | `docker compose up -d qdrant` | `uv run --group playground python playground/qdrant/demo.py` |

`uv run --group playground` installs the Python drivers for these databases the first time.

Each database uses about 200 MB to 1 GB of memory. Stop one when you are done:

```
docker compose stop mongodb
```

`stop` keeps the data. `docker compose down` removes the containers but keeps the named volumes.
Only `docker compose down -v` deletes the data, so do not use `-v` unless you want to start from zero.

How to choose a database: [docs/database-types.md](../docs/database-types.md).
