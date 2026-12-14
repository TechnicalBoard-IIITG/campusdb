# E04: Schema design

**Goal:** Design the projects table with types, keys, defaults and constraints.

**You edit:** `sql/schema.sql`, `CREATE TABLE projects`

**It unlocks:** Running setup, then every project feature

## Background

A **schema** is the design of your tables: the columns, their types and the rules.
Rules (constraints) stop bad data at the door, whatever program writes it:

| Constraint | Meaning |
|---|---|
| `PRIMARY KEY` | identifies each row; unique and never NULL |
| `NOT NULL` | a value is required |
| `UNIQUE` | no two rows can have the same value |
| `DEFAULT x` | the value used when an INSERT leaves the column out |
| `CHECK (...)` | the value must make the condition true |

`GENERATED ALWAYS AS IDENTITY` lets PostgreSQL number the rows. After you edit the file, run
`uv run python scripts/setup.py`. If the table already exists with a mistake, run
`uv run python scripts/reset.py` and then setup again.

## The code you start with

In `sql/schema.sql`:

```sql
CREATE TABLE IF NOT EXISTS projects (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    -- TODO E04: description: text that is never NULL, and '' (empty) when not given.
    -- TODO E04: category: required text that must be one of
    --           'Systems', 'Machine Learning', 'Web Development',
    --           'Mobile Development', 'Cybersecurity', 'Other'.
    -- TODO E04: status: required text, 'Planned' when not given, and one of
    --           'Planned', 'In Progress', 'Completed'.
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

Valid rows are accepted; rows with a missing name or an unknown category are rejected.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

Each column is: name, type, then constraints.

</details>

<details><summary>Hint 2</summary>

CHECK (column IN ('a', 'b')) allows only the listed values.

</details>

<details><summary>Hint 3</summary>

DEFAULT gives the value used when an INSERT leaves the column out.

</details>

<details><summary>Hint 4</summary>

After editing, run: uv run python scripts/setup.py

</details>

## Check your work

```
uv run python scripts/check.py E04
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- Why check the category in the database when the API (Pydantic) already checks it?
- What is the difference between `TEXT NOT NULL DEFAULT ''` and plain `TEXT`?
