# Cheat sheets

Docker and Compose: [docker-cheatsheet.md](docker-cheatsheet.md) · SQL: [sql-cheatsheet.md](sql-cheatsheet.md) ·
uv: [uv-guide.md](uv-guide.md)

## Git

| Task | Command |
|---|---|
| Get the code | `git clone <url> campusdb` |
| What changed? | `git status`, then `git diff` |
| Start your own branch | `git switch -c my-work` |
| Save a step | `git add -A` then `git commit -m "E05: create projects"` |
| History | `git log --oneline` |
| Undo unsaved changes to one file | `git restore app/queries.py` |
| Compare with the original | `git diff main -- app/queries.py` |
| Put work aside for a moment | `git stash`, later `git stash pop` |

Never commit `.env`. It is in `.gitignore`, so `git add -A` skips it.

## HTTP and the API

| Task | Command or address |
|---|---|
| Interactive API docs | http://127.0.0.1:8000/docs |
| List projects | `curl http://127.0.0.1:8000/api/projects` |
| One project | `curl http://127.0.0.1:8000/api/projects/1` |
| Health | `curl http://127.0.0.1:8000/api/health` |
| Create | `curl -X POST http://127.0.0.1:8000/api/projects -H "Content-Type: application/json" -d "{\"name\":\"Demo\",\"category\":\"Other\"}"` |
| Update | `curl -X PATCH http://127.0.0.1:8000/api/projects/1 -H "Content-Type: application/json" -d "{\"status\":\"Completed\"}"` |
| Delete | `curl -X DELETE http://127.0.0.1:8000/api/projects/1` |

On Windows PowerShell use `curl.exe` (plain `curl` there is a different command).

## PostgreSQL (psql)

| Task | Command |
|---|---|
| Open | `docker compose exec postgres psql -U campus_app -d campusdb` |
| Tables / one table | `\dt` / `\d projects` |
| Wide output | `\x` |
| Timing | `\timing` |
| Quit | `\q` |
| Size of a table | `SELECT pg_size_pretty(pg_total_relation_size('projects_large'));` |
| Who is connected | `SELECT usename, application_name, state FROM pg_stat_activity;` |

## MongoDB (mongosh)

| Task | Command |
|---|---|
| Open | `docker compose exec mongodb mongosh -u admin -p --authenticationDatabase admin campus` |
| Collections | `show collections` |
| All documents | `db.students.find()` |
| Filter | `db.students.find({ year: { $gte: 3 } })` |
| Array contains | `db.students.find({ skills: "Python" })` |
| Insert | `db.students.insertOne({ name: "Test", branch: "CSE" })` |
| Update | `db.students.updateOne({ name: "Test" }, { $set: { year: 2 } })` |
| Delete | `db.students.deleteOne({ name: "Test" })` |
| Count | `db.students.countDocuments()` |

## Redis (redis-cli)

| Task | Command |
|---|---|
| Open | `docker compose exec redis redis-cli` |
| Set / get | `SET k "v"` / `GET k` |
| Expire after 30 s | `SET k "v" EX 30`, then `TTL k` |
| Counter | `INCR visits` |
| Hash | `HSET user:1 name "Asha"`, `HGETALL user:1` |
| List | `RPUSH jobs a b`, `LPOP jobs` |
| Delete | `DEL k` |
| Find keys (practice only) | `KEYS demo:*` |

## Backend words

| Word | Meaning |
|---|---|
| API | the URLs a program calls to read and change data |
| Endpoint / route | one URL plus method, such as `POST /api/projects` |
| Request body | the JSON sent with POST or PATCH |
| Query parameter | `?q=robot&status=Completed` |
| Path parameter | the `7` in `/api/projects/7` |
| Status code | the number that says how the request went (200, 404, ...) |
| JSON | the text format the API speaks |
| Validation | checking input before using it (Pydantic) |
| Driver | the library that talks to a database (psycopg) |
| Connection string | the settings to reach a database: host, port, name, user, password |
| Migration | a SQL file that changes the schema step by step |
| Seed data | sample rows loaded for development |
| Environment variable | a setting given to a program from outside (`.env`) |
| CORS | browser rules for calling an API on another address; not needed here because FastAPI serves the page too |
