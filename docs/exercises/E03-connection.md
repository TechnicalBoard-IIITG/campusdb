# E03: Database connection

**Goal:** Connect the backend to PostgreSQL and write a health check query.

**You edit:** `app/queries.py`, `check_connection()`

**It unlocks:** The database status in the top bar

## Background

To talk to PostgreSQL, the backend needs five things: host, port, database name, user and password.
They come from `.env` (see `app/config.py`). Psycopg, the driver, opens the connection and sends SQL.
A **health check** query proves that the whole path works: settings, network, login and the SQL engine.

## The code you start with

In `app/queries.py`, inside `def check_connection() -> dict | None`:

```python
query = """
    -- TODO E03: Write the simplest SQL query that returns one row.
"""
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

The query returns one row.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

Check DB_HOST, DB_PORT, DB_NAME, DB_USER and DB_PASSWORD in .env.

</details>

<details><summary>Hint 2</summary>

A SELECT does not need a FROM clause.

</details>

<details><summary>Hint 3</summary>

The smallest useful query selects one constant number.

</details>

## Check your work

```
uv run python scripts/check.py E03
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- Which value in `.env` would you change if the backend ran inside a container (E16)? Why?
- Stop PostgreSQL with `docker compose stop postgres`. What does the app show? Start it again.
