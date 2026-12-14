# CampusDB

CampusDB is a small web app that tracks student projects. It is also a hands-on workshop:
the app starts with its database features **switched off**, and you switch them on one
by one by finishing short exercises in SQL, Python and Docker.

By the end you will have:

- run PostgreSQL (and, if you want, MongoDB, Redis, Neo4j and Qdrant) in Docker containers;
- designed a table with keys and constraints;
- written the SQL behind create, read, update, delete, search and analytics features;
- linked tables with a foreign key and used JSONB, transactions and an index;
- packaged the backend in a container image (optional).


## What you need

| Tool | Why | Install guide |
|---|---|---|
| Docker Desktop (Windows, macOS) or Docker Engine (Linux) | runs the databases | [Windows](docs/windows-setup.md) · [Linux](docs/linux-setup.md) |
| uv | installs Python 3.12 and the exact packages | [docs/uv-guide.md](docs/uv-guide.md) |
| Git | gets the code and saves your work | [Windows](docs/windows-setup.md#4-git) |
| A code editor | VS Code works well | |

About 8 GB of RAM and 10 GB of free disk space are enough. You do **not** need to install
PostgreSQL or Python yourself.

## Quick start

Windows PowerShell (on Linux use `cp` instead of `Copy-Item`):

```powershell
git clone <repository-url> campusdb
cd campusdb
Copy-Item .env.example .env          # local settings; open it and read the comments
uv sync --locked                     # Python 3.12 and the packages, into .venv
uv run python scripts/doctor.py      # checks your laptop; fix anything marked FAIL
docker compose up -d                 # starts PostgreSQL
uv run python scripts/setup.py       # creates the tables you have finished, loads sample data
uv run fastapi dev app/main.py       # starts the app
```

Open http://127.0.0.1:8000. Most pages say **Locked** at first. That is expected:
open **Workshop Progress** and start with E00.

## The exercises

| | Exercise | You edit | It unlocks |
|---|---|---|---|
| E00 | Environment and Git | `.env` | the app |
| E01 | Docker fundamentals | terminal | Docker |
| E02 | Infrastructure with Compose | `practice/compose.practice.yaml` | a second PostgreSQL |
| E03 | Database connection | `app/queries.py` | database status |
| E04 | Schema design | `sql/schema.sql` | everything about projects |
| E05 | Create | `app/queries.py`, `app/routes.py` | New project |
| E06 | Read | `app/queries.py` | the Projects table |
| E07 | Search and filter | `app/queries.py` | search box and filters |
| E08 | Update | `app/queries.py` | Edit |
| E09 | Delete | `app/queries.py` | Delete |
| E10 | Analytics | `app/queries.py` | Overview and Analytics |
| E11 | Relationships | `sql/migrations/011_students.sql`, `app/queries.py` | Students |
| E12 | JSONB | `sql/migrations/012_metadata.sql`, `app/queries.py` | technologies |
| E13 | Database comparison | `playground/` | Database Playground |
| E14 | Transactions (optional) | `app/queries.py` | student with first project |
| E15 | Indexes (optional) | `sql/migrations/015_indexes.sql` | fast lookups |
| E16 | Containerize (optional) | `Dockerfile` | the app in Docker |

Each exercise has a guide in [docs/exercises/](docs/exercises/). Check your work at any time:

```
uv run python scripts/check.py        # all exercises
uv run python scripts/check.py E05    # one exercise
```

The checks never change your data: database checks run in a transaction that is rolled back.

## Commands you will use

| Command | What it does |
|---|---|
| `uv run fastapi dev app/main.py` | start the app (reloads when you save) |
| `uv run python scripts/doctor.py` | find setup problems (read-only) |
| `uv run python scripts/setup.py` | apply finished SQL files, load sample data |
| `uv run python scripts/check.py [Exx]` | check exercises |
| `uv run python scripts/seed.py --large` | fill the large table for E15 |
| `uv run python scripts/reset.py` | delete the CampusDB tables and start again (asks first) |
| `uv run pytest` | run the tests (unfinished exercises show as SKIPPED) |
| `docker compose ps` | which containers run, and their health |
| `docker compose logs -f postgres` | the database log |
| `docker compose stop` | stop the containers and keep the data |

More: [Docker cheat sheet](docs/docker-cheatsheet.md) · [SQL cheat sheet](docs/sql-cheatsheet.md) ·
[other cheat sheets](docs/cheatsheets.md) · [Troubleshooting](docs/troubleshooting.md).

## How the project is laid out

```
app/            FastAPI backend: config, database helpers, queries, routes, exercise checks
frontend/       the web page: plain HTML, CSS and JavaScript, served by FastAPI
sql/            schema.sql (E04), migrations/ (E11, E12, E15), seed.sql (sample data)
scripts/        doctor, setup, check, seed, reset
infrastructure/ files the containers read when they start for the first time
playground/     demos for PostgreSQL, JSONB, MongoDB, Redis, Neo4j and Qdrant
practice/       the Compose file for exercise E02
tests/          pytest tests; they use a separate test database
docs/           guides, cheat sheets and one page per exercise
compose.yaml    the database containers
compose.app.yaml, Dockerfile   the backend container (E16)
```

## Safety

- Every container port is published on `127.0.0.1` only, so other computers on the network
  cannot reach your databases.
- The passwords in `.env.example` are for your own laptop. Never use them on a server.
  `.env` is in `.gitignore`: do not commit it.
- The tests use their own database (`campusdb_test`) and refuse to run against the app database.
- `docker compose down -v` deletes the database volumes. You will not need it during the workshop.

## Licence

MIT. See [LICENSE](LICENSE).
