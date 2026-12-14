# E11: Relationships

**Goal:** Link projects to their student owners with a foreign key and JOIN them.

**You edit:** `sql/migrations/011_students.sql and app/queries.py`, `owner_id, list_students() and projects_with_owners()`

**It unlocks:** The Students page and owner names on Projects

## Background

A **foreign key** (`owner_id REFERENCES students (id)`) makes PostgreSQL refuse an owner that does
not exist. `ON DELETE SET NULL` keeps a project when its owner is deleted. The column is
**nullable** and added with `ADD COLUMN`, so the projects you already have stay valid
(a *staged* migration); `scripts/seed.py` then fills in owners for the sample data.

- `INNER JOIN` keeps only rows that match on both sides.
- `LEFT JOIN` keeps every row from the left table, with NULLs where nothing matches.

## The code you start with

In `app/queries.py`, inside `def list_students() -> list[dict]`:

```python
query = """
    SELECT s.id, s.full_name, s.email, s.branch, s.year,
           COUNT(p.id) AS project_count
    FROM students s
    -- TODO E11: Join the projects each student owns. Students with no projects
    -- must still appear, with project_count 0. Which JOIN keeps them?
    GROUP BY s.id
    ORDER BY s.full_name
"""
```

In `app/queries.py`, inside `def projects_with_owners() -> list[dict]`:

```python
query = """
    -- TODO E11: Return only projects that have an owner, with these columns:
    --   p.id, p.name, p.status, s.id AS owner_id, s.full_name AS owner_name
    -- Join projects p to students s, and sort by owner name, then project name.
"""
```

In `sql/migrations/011_students.sql`:

```sql
-- TODO E11: Add a nullable owner_id column to projects (same type as students.id)
-- that references students(id). When a student is deleted, keep their projects
-- and set owner_id to NULL. Use ADD COLUMN IF NOT EXISTS so this file can run twice.
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

The Students page lists students with their project counts.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

REFERENCES other_table (column) creates a foreign key.

</details>

<details><summary>Hint 2</summary>

ON DELETE SET NULL keeps the project when its owner is deleted.

</details>

<details><summary>Hint 3</summary>

Students with zero projects need the JOIN that keeps unmatched rows.

</details>

<details><summary>Hint 4</summary>

After editing the SQL file, run: uv run python scripts/setup.py

</details>

## Check your work

```
uv run python scripts/check.py E11
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- Students with no projects must show 0. Which JOIN keeps them, and why does `COUNT(p.id)` give 0 where `COUNT(*)` gives 1?
- How would you model a project with several owners? (Hint: a third table.)
