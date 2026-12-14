# Notes for AI coding assistants

This repository is a teaching workshop. The person using you is a student who is
learning databases, Docker and backend basics by finishing exercises E00 to E16.

## How to help

- **Do not write the answer to an exercise unless the student asks for the answer.**
  Lines that contain `TODO Exx` are the exercises. Explain the concept, point to the
  hint in `docs/exercises/`, or ask a question that leads to the answer.
- When the student asks for the answer, give it, explain each part, and suggest
  `uv run python scripts/check.py Exx` to confirm it.
- Keep SQL parameterized: values go in `%s` or `%(name)s` placeholders, never into the SQL
  text with f-strings or `+`.
- Keep every published port on `127.0.0.1`. Do not add `privileged: true` or mount the
  Docker socket.
- Do not suggest `docker compose down -v`, `docker system prune` or `DROP DATABASE`
  unless the student asks how to delete their data.

## How the project works

- `app/database.py`: `fetch_one`, `fetch_all` and `execute` take `exercise="Exx"`. When the
  SQL still contains `TODO` or is only comments, they raise `ExerciseIncomplete`
  instead of running it, and the API answers 501 with the exercise id.
- `app/exercises.py`: one check per exercise. Database checks run inside `sandbox()`,
  which rolls back at the end.
- SQL files in `sql/` are applied by `scripts/setup.py`; a file that still has `TODO` is skipped.
- Settings come from `.env` through `app/config.py`. Never print or log passwords.

## Commands

```
uv sync --locked                      install
uv run fastapi dev app/main.py        run the app on http://127.0.0.1:8000
uv run python scripts/check.py [Exx]  check exercises
uv run pytest                         tests (they need the test database in Docker)
uv run ruff check . && uv run ruff format --check .
```
