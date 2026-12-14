-- Exercise E15 (optional): indexes.
--
-- 1. Fill the large table:          uv run python scripts/seed.py --large
-- 2. Measure without an index:      see playground/postgres/explain.sql
-- 3. Add the index below, then run: uv run python scripts/setup.py
-- 4. Measure again and compare the plans.

CREATE TABLE IF NOT EXISTS projects_large (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name       TEXT NOT NULL,
    category   TEXT NOT NULL,
    status     TEXT NOT NULL,
    owner_id   BIGINT,
    created_at TIMESTAMPTZ NOT NULL
);

-- TODO E15: Create a B-tree index named projects_large_owner_id_idx
-- on the owner_id column of projects_large. Use IF NOT EXISTS.
