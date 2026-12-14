-- Exercise E04: design the projects table.
--
-- After you change this file, run:   uv run python scripts/setup.py
-- Category and status values must match exactly, including capital letters.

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
