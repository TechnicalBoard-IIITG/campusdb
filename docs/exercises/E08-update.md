# E08: Update projects

**Goal:** Change only the fields that were sent, for one project.

**You edit:** `app/queries.py`, `update_project()`

**It unlocks:** Edit on the Projects page

## Background

`PATCH /api/projects/{id}` sends only the fields that change. `COALESCE(new, old)` keeps the old value
when the new one is NULL (not sent). `WHERE id = ...` limits the change to one row: an UPDATE
without WHERE changes **every** row. When no row matches, `RETURNING *` returns nothing and the API answers 404.

## The code you start with

In `app/queries.py`, inside `def update_project(project_id: int, changes: dict[str, Any]) -> dict | None`:

```python
query = """
    UPDATE projects
    SET name = COALESCE(%(name)s, name)
    -- TODO E08: Set description, category and status the same way.
    -- COALESCE keeps the old value when the new one is NULL (not sent).
    -- TODO E08: Change only the project whose id is %(id)s.
    -- Without this condition, EVERY project would change.
    RETURNING *
"""
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

Editing a project saves only that project.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

COALESCE(a, b) returns a, or b when a is NULL.

</details>

<details><summary>Hint 2</summary>

Separate the column assignments in SET with commas.

</details>

<details><summary>Hint 3</summary>

WHERE id = %(id)s limits the change to one row.

</details>

## Check your work

```
uv run python scripts/check.py E08
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- With COALESCE, how could a client set a description back to an empty value? (Hint: NULL vs '')
- Why is PATCH used here and not PUT?
