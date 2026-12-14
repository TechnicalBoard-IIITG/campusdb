# PostgreSQL: relational

Data lives in **tables** of rows and columns. Keys link the tables, and constraints
(NOT NULL, UNIQUE, CHECK, FOREIGN KEY) stop bad data before it is saved.
SQL asks questions across tables with JOIN, and transactions make several changes
succeed or fail together.

**Use it for:** structured data with relationships and rules: accounts, orders, courses, projects.
**Think twice when:** every record has a different shape and nothing links them, or you need
millisecond caching of throwaway values (Redis fits better).

## Try it

Open a SQL shell in the container:

```
docker compose exec postgres psql -U campus_app -d campusdb
```

Useful psql commands: `\dt` (tables), `\d projects` (one table), `\x` (wide rows), `\q` (quit).

Run the demo file (it only reads):

```
docker compose exec postgres psql -U campus_app -d campusdb -f /playground/postgres/demo.sql
```

Exercise E15 uses [explain.sql](explain.sql) to compare query plans with and without an index.

## Questions to answer

1. Which students own more than three projects? (JOIN, GROUP BY, HAVING)
2. What happens if you insert a project with `owner_id = 999999`? Why?
3. Delete a student in a transaction, look at their projects, then `ROLLBACK`.
