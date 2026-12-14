# E13: Database comparison

**Goal:** Start MongoDB or Redis in Docker and explore a different data model.

**You edit:** `playground/`

**It unlocks:** The Database Playground page

## Background

There is no best database, only a good fit for an access pattern: relational for linked data with
rules, documents for records read whole, key-value for fast lookups by key, graphs for connections,
vectors for similarity. Many real systems use PostgreSQL plus one or two of these.
More: [Database types](../database-types.md).

## Steps

1. Read the Database Playground page in the app.
2. Start one optional database (each needs memory, so start one at a time):
   ```
   docker compose up -d mongodb      # or: redis, neo4j, qdrant
   ```
3. Run its demo and read the output:
   ```
   uv run --group playground python playground/mongodb/demo.py
   ```
4. Answer the questions in its README (for example `playground/mongodb/README.md`).
5. Stop it when you are done: `docker compose stop mongodb`.

## Expected result

MongoDB or Redis is running and you tried its demo.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

docker compose up -d mongodb

</details>

<details><summary>Hint 2</summary>

uv run --group playground python playground/mongodb/demo.py

</details>

<details><summary>Hint 3</summary>

Open playground/mongodb/README.md for the exercises.

</details>

## Check your work

```
uv run python scripts/check.py E13
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- CampusDB wants to cache the analytics page for 60 seconds. Which database fits?
- Could CampusDB run on MongoDB alone? What would get harder?
