# E15: Indexes and performance (optional)

**Goal:** Measure a query with EXPLAIN ANALYZE before and after adding an index.

**You edit:** `sql/migrations/015_indexes.sql`, `CREATE INDEX`

**It unlocks:** Faster lookups on projects_large

## Background

Without an index, PostgreSQL finds rows by reading the whole table (**Seq Scan**). A B-tree index is a
sorted structure that leads straight to the matching rows (**Index Scan** or **Bitmap Index Scan**).
Indexes cost disk space and make every INSERT and UPDATE a little slower, so add them for the
queries you actually run.

1. `uv run python scripts/seed.py --large` (200,000 rows)
2. Measure: `docker compose exec postgres psql -U campus_app -d campusdb -f /playground/postgres/explain.sql`
3. Add the index in `sql/migrations/015_indexes.sql`, run `uv run python scripts/setup.py`
4. Measure again and compare the plans and the Execution Time.

## The code you start with

In `sql/migrations/015_indexes.sql`:

```sql
-- TODO E15: Create a B-tree index named projects_large_owner_id_idx
-- on the owner_id column of projects_large. Use IF NOT EXISTS.
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

The plan for a selective owner_id query changes from Seq Scan to an index scan.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

First run: uv run python scripts/seed.py --large

</details>

<details><summary>Hint 2</summary>

CREATE INDEX name ON table (column)

</details>

<details><summary>Hint 3</summary>

PostgreSQL may still choose a Seq Scan when a query returns many rows.

</details>

## Check your work

```
uv run python scripts/check.py E15
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- Why does the second query in explain.sql still use a Seq Scan?
- Which columns of `projects` would you index for the app's queries?
