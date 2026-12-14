-- Exercise E11: students own projects.
--
-- This change is staged so that nothing you built before breaks:
--   1. create the students table (given below);
--   2. add owner_id to projects as a NULLABLE column, so existing projects stay valid;
--   3. scripts/seed.py then backfills owners for the seed projects.
--
-- After you change this file, run:   uv run python scripts/setup.py

CREATE TABLE IF NOT EXISTS students (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name  TEXT NOT NULL,
    email      TEXT NOT NULL UNIQUE,
    branch     TEXT NOT NULL,
    year       SMALLINT NOT NULL CHECK (year BETWEEN 1 AND 5),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- TODO E11: Add a nullable owner_id column to projects (same type as students.id)
-- that references students(id). When a student is deleted, keep their projects
-- and set owner_id to NULL. Use ADD COLUMN IF NOT EXISTS so this file can run twice.
