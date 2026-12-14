# E07: Search and filter

**Goal:** Filter projects by text, category and status with query parameters.

**You edit:** `app/queries.py`, `search_projects()`

**It unlocks:** Search and filters on the Projects page

## Background

Filters arrive as **query parameters**: `/api/projects?q=robot&status=Completed`.
`ILIKE` matches a pattern and ignores letter case; `%` matches any text, so the code sends `%robot%`.
An optional filter is written so that a NULL parameter keeps every row:

```sql
(%(status)s::text IS NULL OR status = %(status)s)
```

The `::text` tells PostgreSQL the type of a parameter that may be NULL.

## The code you start with

In `app/queries.py`, inside `def search_projects(`:

```python
query = """
    SELECT *
    FROM projects
    WHERE (name ILIKE %(pattern)s OR description ILIKE %(pattern)s)
    -- TODO E07: Add two optional filters with AND. When %(category)s is NULL, keep
    -- every category; otherwise keep only that category. Do the same for status.
    -- Write the NULL test as %(category)s::text IS NULL so PostgreSQL knows its type.
    -- TODO E07: Sort newest first (created_at, then id) and keep at most %(limit)s rows.
"""
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

The search box and both filters work.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

Combine conditions with AND.

</details>

<details><summary>Hint 2</summary>

(%(status)s::text IS NULL OR status = %(status)s) makes a filter optional.

</details>

<details><summary>Hint 3</summary>

Keep ORDER BY and LIMIT after the WHERE clause.

</details>

## Check your work

```
uv run python scripts/check.py E07
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- Why does the search use `%(pattern)s` and not put the text into the SQL?
- What happens to the speed of `ILIKE '%robot%'` on a million rows? (See E15.)
