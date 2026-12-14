# E10: Analytics

**Goal:** Use aggregate functions to fill the dashboard.

**You edit:** `app/queries.py`, `category_counts() and project_overview()`

**It unlocks:** Overview and Analytics

## Background

Aggregate functions turn many rows into one value: `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`.
`GROUP BY category` gives one result row per category. `COUNT(*) FILTER (WHERE ...)` counts only
some rows. `(status = 'Completed')::int` is 1 or 0, so its average is the completed fraction.

## The code you start with

In `app/queries.py`, inside `def category_counts() -> list[dict]`:

```python
query = """
    -- TODO E10: Count the projects in each category.
    -- Return two columns named category and total, biggest total first.
    -- status_counts() above does the same for status.
"""
```

In `app/queries.py`, inside `def project_overview() -> dict`:

```python
query = """
    -- TODO E10: Return one row with three columns:
    --   total            the number of projects
    --   completed        the number of projects whose status is 'Completed'
    --   completion_rate  the percentage of completed projects, rounded to 1 decimal.
    -- Hint: (status = 'Completed')::int is 1 or 0, and AVG of 1s and 0s is a fraction.
"""
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

The Overview tiles and the Analytics charts show numbers.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

status_counts() is a complete example for one column.

</details>

<details><summary>Hint 2</summary>

COUNT(*) FILTER (WHERE condition) counts only some rows.

</details>

<details><summary>Hint 3</summary>

ROUND(value, 1) rounds to one decimal.

</details>

## Check your work

```
uv run python scripts/check.py E10
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- What is the difference between `WHERE` and `HAVING`?
- Why does the dashboard compute the totals in SQL and not in JavaScript?
