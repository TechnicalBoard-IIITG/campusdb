# Troubleshooting

Start with `uv run python scripts/doctor.py`. It checks everything below and prints the fix.

## Docker

| Symptom | Cause | Fix |
|---|---|---|
| `docker: command not found` / not recognized | Docker is not installed, or the terminal was open before the install | install it, then open a new terminal |
| `Cannot connect to the Docker daemon` / `error during connect` | the engine is not running | start Docker Desktop and wait for "Engine running" (Linux: `sudo systemctl start docker`) |
| `permission denied ... docker.sock` (Linux) | your user is not in the `docker` group | `sudo usermod -aG docker $USER`, log out and in |
| `Bind for 127.0.0.1:5432 failed: port is already allocated` | another program uses the port, often a local PostgreSQL | set `POSTGRES_PORT=5433` and `DB_PORT=5433` in `.env`, then `docker compose up -d` |
| `required variable ... is missing a value` | `.env` is missing or lacks a line | copy `.env.example` to `.env` again, or add the line |
| Service stays `starting` / `unhealthy` | it is still starting, or it fails | `docker compose logs postgres` and read the last lines |
| Neo4j exits after a few seconds | not enough memory, or a password shorter than 8 characters | stop other containers; use a longer `NEO4J_PASSWORD` and delete `campusdb_neo4j-data` |
| `no space left on device` | Docker's disk is full | `docker system df`; remove images you no longer need with `docker image rm` |
| Init script fails with `$'\r': command not found` | the script got Windows line endings | `git checkout -- infrastructure/`, then delete the volume and start again |

## Database connection

| Message in the app or in check.py | Fix |
|---|---|
| "Nothing answers at localhost:5432" | `docker compose up -d`, then `docker compose ps` must say healthy |
| "PostgreSQL rejected the login" | `DB_USER`/`DB_PASSWORD` in `.env` differ from what the database was created with (see below) |
| "database ... does not exist" | the init script did not run: the volume existed before. See below |
| "The tables are not ready" / `relation "projects" does not exist` | finish E04, then `uv run python scripts/setup.py` |
| `column "owner_id" does not exist` | finish E11, then setup |
| `column "metadata" does not exist` | finish E12, then setup |

### "I changed the passwords in .env and now nothing logs in"

PostgreSQL reads the passwords and creates the users **only on the first start**, when its volume is
empty. Either put the old values back in `.env`, or start the database from zero (this deletes its data):

```
docker compose down
docker volume rm campusdb_postgres-data
docker compose up -d
uv run python scripts/setup.py
```

## Exercises

| Situation | What to do |
|---|---|
| check.py says **To do** after you edited the file | did you remove every line with `TODO`? Did you save? For SQL files, did you run setup.py? |
| **Not right yet** | read the message: it says which behaviour is wrong |
| **Waiting: finish E04 first** | that exercise is needed before this one can be checked |
| setup.py says a SQL file has an error | the message names the file and the problem; fix it and run setup.py again |
| The table already exists with a wrong design | `uv run python scripts/reset.py`, fix `sql/schema.sql`, then setup.py |
| `syntax error at or near` | a missing comma, bracket or quote near the word it names |
| `could not determine data type of parameter` | add `::text` after the placeholder in the NULL test: `%(status)s::text IS NULL` |
| `IndexError: tuple index out of range` / wrong number of parameters | count the `%s` placeholders and the values; they must match |

## Python and uv

| Symptom | Fix |
|---|---|
| `uv: command not found` | open a new terminal; or reinstall uv ([uv guide](uv-guide.md)) |
| `ModuleNotFoundError: No module named 'app'` | run commands from the `campusdb` folder, with `uv run` |
| `ModuleNotFoundError: pymongo` (or redis, neo4j, qdrant_client) | add `--group playground`: `uv run --group playground python ...` |
| `uv sync --locked` says the lock file needs updating | someone edited `pyproject.toml`; `git checkout -- pyproject.toml uv.lock` |
| The app does not reload | stop it (Ctrl+C) and start `uv run fastapi dev app/main.py` again |
| `Address already in use` on port 8000 | another copy is running; stop it, or use `--port 8002` |

## The web page

| Symptom | Fix |
|---|---|
| "Backend offline" | the `fastapi dev` terminal stopped or shows an error |
| Old page after a change | hard reload: Ctrl+Shift+R |
| Every card says Locked | normal at the start; open Workshop Progress |
