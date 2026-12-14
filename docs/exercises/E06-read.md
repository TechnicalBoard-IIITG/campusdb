# E06: Read projects

**Goal:** Return all projects as a list, newest first.

**You edit:** `app/queries.py`, `list_projects()`

**It unlocks:** The Projects table and the Overview

## Background

`SELECT` returns a result set. Psycopg turns each row into a Python dict, and FastAPI turns the
list into JSON for the browser. Without `ORDER BY`, PostgreSQL may return rows in any order;
sort by `created_at` and then by `id`, so two projects created in the same second still have a fixed order.

## The code you start with

In `app/queries.py`, inside `def list_projects(limit: int = 200) -> list[dict]`:

```python
query = """
    -- TODO E06: Return every column of the projects, newest first
    -- (by created_at, then by id). Keep the LIMIT line.
    LIMIT %s
"""
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

The Projects page lists every project.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

SELECT * returns every column.

</details>

<details><summary>Hint 2</summary>

ORDER BY column DESC sorts from high to low.

</details>

<details><summary>Hint 3</summary>

Sort by two columns with a comma between them.

</details>

## Check your work

```
uv run python scripts/check.py E06
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- Why is `LIMIT` a parameter and not part of the SQL text?
- What does the browser receive? Open http://127.0.0.1:8000/api/projects
