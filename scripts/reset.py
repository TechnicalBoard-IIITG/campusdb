"""Delete the CampusDB tables and start again from an empty application database.

    uv run python scripts/reset.py            asks before it deletes anything
    uv run python scripts/reset.py --yes      no question (for instructors)

It drops only the CampusDB tables (projects, students, projects_large) in the
application database named in .env. It does not touch Docker, other databases,
or your code. After a reset, run:  uv run python scripts/setup.py
"""

import argparse

import _common
from _common import heading, say

from app.config import get_settings
from app.database import connect
from app.services import connection_advice

TABLES = ["projects_large", "projects", "students"]


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    args = parser.parse_args()

    settings = get_settings()
    heading(f"Reset {settings.describe()}")
    print(f"  This deletes the tables {', '.join(TABLES)} and ALL their rows.")
    if not args.yes:
        answer = input(f"  Type the database name ({settings.db_name}) to continue: ").strip()
        if answer != settings.db_name:
            say("info", "Nothing was changed.")
            return 1

    error = _common.wait_for_database(10)
    if error:
        say("fail", "Cannot connect to PostgreSQL.", connection_advice(error))
        return 1
    with connect() as conn, conn.transaction():
        for table in TABLES:
            conn.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
            say("ok", f"Dropped {table} (if it existed)")
    heading("Next: uv run python scripts/setup.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
