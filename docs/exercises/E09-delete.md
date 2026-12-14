# E09: Delete projects

**Goal:** Delete exactly one project and answer 204, or 404 if it does not exist.

**You edit:** `app/queries.py`, `delete_project()`

**It unlocks:** Delete on the Projects page

## Background

`DELETE FROM projects` with no WHERE deletes every project. With `WHERE id = %s RETURNING id`,
one row goes, and the returned id tells you whether anything was deleted (204) or not (404).

## The code you start with

In `app/queries.py`, inside `def delete_project(project_id: int) -> bool`:

```python
query = """
    -- TODO E09: Delete only the project whose id is %s, and return its id.
    -- Think before you run it: what would DELETE FROM projects do on its own?
"""
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

Deleting a project removes only that project.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

DELETE FROM table WHERE condition

</details>

<details><summary>Hint 2</summary>

RETURNING id tells you whether a row was deleted.

</details>

## Check your work

```
uv run python scripts/check.py E09
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- In E11, students own projects. What should happen to a student's projects when the student is deleted?
- Many apps "soft delete" (set `deleted_at`) instead. What are the gains and costs?
