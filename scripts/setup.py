"""Create or update the CampusDB tables, then load the sample data.

    uv run python scripts/setup.py              apply the SQL files, then seed
    uv run python scripts/setup.py --no-seed    apply the SQL files only

Run it again after every change to a file in sql/. It is safe to run many times:
the SQL files use IF NOT EXISTS, and the seed never makes duplicates.
A SQL file that still contains TODO is skipped, so an unfinished exercise is never run.
"""

import argparse

import _common
from _common import heading, say

from app.config import get_settings
from app.database import apply_schema, connect
from app.services import connection_advice


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--no-seed", action="store_true", help="do not load the sample data")
    args = parser.parse_args()

    settings = get_settings()
    heading(f"Connecting to {settings.describe()}")
    error = _common.wait_for_database(60)
    if error:
        say("fail", "PostgreSQL did not accept the connection.", connection_advice(error))
        return 1
    say("ok", "Connected")

    heading("Schema")
    failed = False
    with connect() as conn:
        conn.autocommit = True
        for result in apply_schema(conn):
            if result.status == "applied":
                say("ok", f"{result.file} ({result.exercise})")
            elif result.status == "pending":
                say("todo", f"{result.file} ({result.exercise}): has TODO lines, skipped")
            else:
                failed = True
                say(
                    "fail",
                    f"{result.file} ({result.exercise}): {result.message}",
                    "Fix the SQL in this file, then run this script again.",
                )
        if not args.no_seed:
            import seed

            seed.seed(conn)

    heading("Next")
    print("  Start the app:   uv run fastapi dev app/main.py")
    print("  Check progress:  uv run python scripts/check.py")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
