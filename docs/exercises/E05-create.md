# E05: Create projects

**Goal:** Insert a project with a parameterized query and return it with HTTP 201.

**You edit:** `app/queries.py and app/routes.py`, `create_project() and add_project()`

**It unlocks:** The New project button

## Background

`POST /api/projects` receives JSON. FastAPI and Pydantic validate it first (`app/schemas.py`), so a
missing name or an unknown category never reaches the database. Then an `INSERT ... RETURNING *`
adds the row and returns it, with its new id and `created_at`, in one round trip.

**Never** build SQL with f-strings: `f"... VALUES ('{name}')"` lets a project called
`x'); DROP TABLE projects; --` run its own SQL. With `%s`, the value travels separately and is never read as SQL.

## The code you start with

In `app/queries.py`, inside `def create_project(name: str, description: str, category: str, status: str) -> dict`:

```python
query = """
    -- TODO E05: Insert a new project into the projects table.
    -- Use one %s placeholder per value, in this order: name, description, category, status.
    -- End with a clause that returns the whole new row, including its new id.
"""
```

In `app/routes.py`, inside `def add_project(project: ProjectCreate) -> dict`:

```python
# TODO E05: Replace todo("E05") with a call to queries.create_project(...)
# that passes the validated fields of `project`: name, description, category, status.
row = todo("E05")
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

A new project appears in the table after you save the form.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

INSERT INTO table (columns) VALUES (placeholders)

</details>

<details><summary>Hint 2</summary>

Never put values into the SQL text: always use %s.

</details>

<details><summary>Hint 3</summary>

In the route, project.name, project.category and so on hold the validated values.

</details>

## Check your work

```
uv run python scripts/check.py E05
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- Try to create a project with a name that is already used. Which HTTP status do you get, and which constraint caused it?
- Why does a successful create answer 201 and not 200?
