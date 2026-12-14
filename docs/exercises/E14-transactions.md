# E14: Transactions (optional)

**Goal:** Make several related changes succeed together or fail together.

**You edit:** `app/queries.py`, `create_student_with_project()`

**It unlocks:** Student with first project, on the Students page

## Background

A **transaction** groups statements: either all of them are saved (COMMIT) or none are (ROLLBACK).
This is the A, *atomicity*, of ACID. `database.transaction()` is a context manager:
everything inside the `with` block uses one transaction, and an error inside it rolls all of it back.

## The code you start with

In `app/queries.py`, inside `def create_student_with_project(student: dict, project: dict) -> dict`:

```python
# TODO E14: These three steps must succeed together or fail together.
# Right now, if the project name is taken, the student is still created.
# Put the three steps inside one transaction (see database.transaction()).
new_student = create_student(**student)
new_project = create_project(
    project["name"], project.get("description", ""), project["category"], "Planned"
)
new_project = assign_owner(new_project["id"], new_student["id"])
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

A failed project insert leaves no half-created student behind.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

database.transaction() is a context manager: use it with 'with'.

</details>

<details><summary>Hint 2</summary>

Indent the three steps inside the with block.

</details>

## Check your work

```
uv run python scripts/check.py E14
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- Without the transaction, create a student with a project name that is taken. What is left in the students table?
- Name a real system where a half-finished change would be a serious problem.
