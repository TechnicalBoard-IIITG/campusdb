"""Load the CampusDB sample data.

    uv run python scripts/seed.py            seed every table that exists
    uv run python scripts/seed.py --large    also fill projects_large for E15 (about 200,000 rows)

Every section can run again without making duplicates. A section is skipped
when the exercise that creates its table or column is not done yet.
"""

import argparse
import re

import _common
from _common import heading, say

from app.database import column_exists, connect, table_exists

SEED_FILE = _common.ROOT / "sql" / "seed.sql"
LARGE_ROWS = 200_000

REQUIREMENTS = {
    "projects": lambda conn: table_exists(conn, "projects"),
    "students": lambda conn: table_exists(conn, "students"),
    "owners": lambda conn: (
        column_exists(conn, "projects", "owner_id") and table_exists(conn, "students")
    ),
    "metadata": lambda conn: column_exists(conn, "projects", "metadata"),
}

LARGE_TABLE = """
CREATE TABLE IF NOT EXISTS projects_large (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name       TEXT NOT NULL,
    category   TEXT NOT NULL,
    status     TEXT NOT NULL,
    owner_id   BIGINT,
    created_at TIMESTAMPTZ NOT NULL
)
"""

# Deterministic: row n always gets the same values.
LARGE_FILL = """
INSERT INTO projects_large (name, category, status, owner_id, created_at)
SELECT 'Project ' || n,
       (ARRAY['Systems', 'Machine Learning', 'Web Development',
              'Mobile Development', 'Cybersecurity', 'Other'])[1 + mod(n, 6)],
       (ARRAY['Planned', 'In Progress', 'Completed'])[1 + mod(n * 7, 3)],
       1 + mod(n * 7919, 20000),
       TIMESTAMPTZ '2020-01-01' + mod(n, 1500) * INTERVAL '1 day'
FROM generate_series(1, %s) AS n
"""


def sections() -> list[tuple[str, str]]:
    text = SEED_FILE.read_text(encoding="utf-8")
    parts = re.split(r"^-- section: (\w+).*$", text, flags=re.MULTILINE)
    return [(parts[i], parts[i + 1]) for i in range(1, len(parts), 2)]


def seed(conn) -> None:
    heading("Sample data")
    for name, sql in sections():
        if not REQUIREMENTS[name](conn):
            needs = "E04" if name == "projects" else "E12" if name == "metadata" else "E11"
            say("skip", f"{name}: the table or column is not there yet (needs {needs})")
            continue
        with conn.transaction():
            rows = conn.execute(sql).rowcount
        say("ok", f"{name}: {rows} rows added or updated")


def seed_large(conn) -> None:
    heading("Large table for E15")
    with conn.transaction():
        conn.execute(LARGE_TABLE)
        existing = conn.execute("SELECT COUNT(*) AS n FROM projects_large").fetchone()["n"]
        if existing >= LARGE_ROWS:
            say("ok", f"projects_large already has {existing:,} rows")
            return
        conn.execute("TRUNCATE projects_large RESTART IDENTITY")
        conn.execute(LARGE_FILL, (LARGE_ROWS,))
    conn.execute("ANALYZE projects_large")
    say("ok", f"projects_large now has {LARGE_ROWS:,} rows")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--large", action="store_true", help="also fill projects_large for E15")
    args = parser.parse_args()

    error = _common.wait_for_database(10)
    if error:
        from app.services import connection_advice

        say("fail", "Cannot connect to PostgreSQL.", connection_advice(error))
        return 1
    with connect() as conn:
        conn.autocommit = True
        seed(conn)
        if args.large:
            seed_large(conn)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
