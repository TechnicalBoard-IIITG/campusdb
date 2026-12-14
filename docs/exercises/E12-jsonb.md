# E12: JSONB metadata

**Goal:** Store flexible metadata as JSONB and query inside it.

**You edit:** `sql/migrations/012_metadata.sql and app/queries.py`, `metadata column and projects_by_technology()`

**It unlocks:** Technologies on Projects and Analytics

## Background

`JSONB` stores JSON in a binary form that PostgreSQL can search and index. It fits fields that vary
between rows, such as the technologies and links of a project. Keep fields that every row has, and
that you filter on, as normal columns.

| Operator | Example | Result |
|---|---|---|
| `->` | `metadata -> 'technologies'` | the array, as JSON |
| `->>` | `metadata ->> 'github'` | text |
| `?` | `metadata -> 'technologies' ? 'Rust'` | true if the array has `"Rust"` |
| `@>` | `metadata @> '{"tags": ["team"]}'` | true if it contains that JSON |

## The code you start with

In `app/queries.py`, inside `def projects_by_technology(technology: str) -> list[dict]`:

```python
query = """
    SELECT id, name, category, status, metadata
    FROM projects
    -- TODO E12: Keep only projects whose metadata "technologies" array contains
    -- the text in %s. Use the -> operator to reach the array, then ? to test it.
    ORDER BY name
"""
```

In `sql/migrations/012_metadata.sql`:

```sql
-- TODO E12: Add a metadata column to projects. It holds JSONB, is never NULL,
-- and is an empty JSON object when not given. Use ADD COLUMN IF NOT EXISTS.
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

Technologies appear on projects, and the technology filter works.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

The type is JSONB; an empty object is written '{}'::jsonb.

</details>

<details><summary>Hint 2</summary>

metadata -> 'technologies' returns the array as JSON.

</details>

<details><summary>Hint 3</summary>

The ? operator asks: does this array contain this text?

</details>

## Check your work

```
uv run python scripts/check.py E12
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- When would you move a JSONB field into a real column?
- Try the demo: `docker compose exec postgres psql -U campus_app -d campusdb -f /playground/jsonb/demo.sql`
