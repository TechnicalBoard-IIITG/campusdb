# SQL cheat sheet (PostgreSQL)

Open a shell: `docker compose exec postgres psql -U campus_app -d campusdb`

## psql commands

| Command | Does |
|---|---|
| `\dt` | list tables |
| `\d projects` | columns, indexes and constraints of a table |
| `\x` | switch wide (one column per line) output on and off |
| `\timing` | show how long each query takes |
| `\i file.sql` | run a file |
| `\q` | quit |

End every SQL statement with `;`. Strings use single quotes: `'Completed'`.

## Read

```sql
SELECT * FROM projects;
SELECT name, status FROM projects WHERE category = 'Systems';
SELECT * FROM projects WHERE status IN ('Planned', 'In Progress');
SELECT * FROM projects WHERE name ILIKE '%robot%';      -- any case, any position
SELECT * FROM projects WHERE owner_id IS NULL;           -- not "= NULL"
SELECT * FROM projects ORDER BY created_at DESC, id DESC LIMIT 10;
SELECT DISTINCT category FROM projects;
```

## Aggregate

```sql
SELECT COUNT(*) FROM projects;
SELECT category, COUNT(*) AS total FROM projects GROUP BY category ORDER BY total DESC;
SELECT COUNT(*) FILTER (WHERE status = 'Completed') AS completed FROM projects;
SELECT ROUND(100 * AVG((status = 'Completed')::int), 1) AS percent FROM projects;
SELECT owner_id, COUNT(*) FROM projects GROUP BY owner_id HAVING COUNT(*) > 3;
```

`WHERE` filters rows before grouping; `HAVING` filters groups after.

## Join

```sql
-- only projects with an owner
SELECT p.name, s.full_name
FROM projects p
INNER JOIN students s ON s.id = p.owner_id;

-- every student, with 0 for those without projects
SELECT s.full_name, COUNT(p.id) AS projects
FROM students s
LEFT JOIN projects p ON p.owner_id = s.id
GROUP BY s.id;
```

## Write

```sql
INSERT INTO projects (name, category) VALUES ('Test', 'Other') RETURNING *;
UPDATE projects SET status = 'Completed' WHERE id = 7 RETURNING *;
DELETE FROM projects WHERE id = 7 RETURNING id;
```

**Always write the WHERE before you run an UPDATE or DELETE.** Practise inside a transaction:

```sql
BEGIN;
DELETE FROM projects WHERE category = 'Other';
SELECT COUNT(*) FROM projects;
ROLLBACK;   -- undo; COMMIT would keep it
```

## Structure

```sql
CREATE TABLE IF NOT EXISTS t (
    id   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    kind TEXT NOT NULL DEFAULT 'a' CHECK (kind IN ('a', 'b'))
);
ALTER TABLE t ADD COLUMN IF NOT EXISTS note TEXT;
ALTER TABLE t ADD COLUMN IF NOT EXISTS parent_id BIGINT REFERENCES t (id) ON DELETE SET NULL;
CREATE INDEX IF NOT EXISTS t_name_idx ON t (name);
DROP TABLE IF EXISTS t;   -- deletes the table and its data
```

## JSONB

```sql
SELECT metadata -> 'technologies' FROM projects;          -- JSON
SELECT metadata ->> 'github' FROM projects;               -- text
SELECT * FROM projects WHERE metadata -> 'technologies' ? 'Python';
SELECT * FROM projects WHERE metadata @> '{"tags": ["team"]}';
SELECT jsonb_array_elements_text(metadata -> 'technologies') FROM projects;
```

## Performance

```sql
EXPLAIN SELECT * FROM projects_large WHERE owner_id = 42;            -- the plan
EXPLAIN ANALYZE SELECT * FROM projects_large WHERE owner_id = 42;    -- runs it and times it
```

## Parameters in Python (psycopg)

```python
conn.execute("SELECT * FROM projects WHERE id = %s", (project_id,))
conn.execute("SELECT * FROM projects WHERE status = %(status)s", {"status": "Completed"})
```

A tuple with one value needs a comma: `(project_id,)`.
