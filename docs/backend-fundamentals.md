# Backend fundamentals

## The path of one click

```
Browser                FastAPI backend                         PostgreSQL
(frontend/app.js)      (app/)                                  (Docker)
   |  GET /api/projects?q=robot  |                                   |
   |---------------------------->| routes.py: get_projects()         |
   |                             | queries.py: search_projects()     |
   |                             |   SELECT ... ILIKE %(pattern)s -->|
   |                             |<-------------------- rows --------|
   |<---- 200 JSON [{...}, ...] -|                                   |
   | renders the table           |                                   |
```

The browser never talks to the database. It talks to the API, and only the backend has the
database password.

## HTTP in one table

| Method | Means | CampusDB | Success |
|---|---|---|---|
| GET | read | `GET /api/projects` | 200 |
| POST | create | `POST /api/projects` | 201 |
| PATCH | change some fields | `PATCH /api/projects/7` | 200 |
| DELETE | remove | `DELETE /api/projects/7` | 204 |

Status codes the app uses:

| Code | Meaning | When |
|---|---|---|
| 200, 201, 204 | success | |
| 404 | not found | the project id does not exist |
| 409 | conflict | the name is already used (UNIQUE) |
| 422 | invalid input | Pydantic or a CHECK constraint rejected it |
| 501 | not implemented | the exercise for this feature is not done yet |
| 503 | service unavailable | the database is not reachable, or a table is missing |
| 500 | server error | a bug, often in SQL |

## The layers in `app/`

| File | Job |
|---|---|
| `main.py` | creates the app, turns database errors into clear JSON, serves `frontend/` |
| `routes.py` | URLs: reads the request, calls queries, picks the status code |
| `schemas.py` | Pydantic models: what valid input looks like |
| `queries.py` | the SQL, one function per question |
| `database.py` | connections, transactions, the exercise guard |
| `config.py` | settings from `.env` |
| `exercises.py`, `services.py` | workshop checks, health and environment pages |

Keeping SQL in `queries.py` means the routes stay short and every query is easy to find and test.

## Validation in two places

Pydantic checks the shape of the input (types, lengths, allowed values) and answers 422 with the
field that is wrong. The database checks the rules again with constraints. The first gives friendly
errors; the second protects the data from every other path in.

## Try the API by hand

FastAPI writes interactive documentation for you: http://127.0.0.1:8000/docs

```
curl http://127.0.0.1:8000/api/projects?limit=2
curl -X POST http://127.0.0.1:8000/api/projects -H "Content-Type: application/json" -d "{\"name\": \"Test\", \"category\": \"Other\"}"
```

On Windows PowerShell, `curl` may be an alias of `Invoke-WebRequest`; use `curl.exe` or the `/docs` page.
