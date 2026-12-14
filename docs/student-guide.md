# Student guide

Welcome. In this workshop you build the database part of CampusDB, a web app that tracks
student projects. The web page and the API are ready. The SQL and the Docker setup are yours.

## How a session works

1. **Before the workshop:** follow [Windows setup](windows-setup.md) or [Linux setup](linux-setup.md)
   and finish E00. Run `uv run python scripts/doctor.py` until nothing says FAIL.
2. **In the room:** the instructor explains a concept for a few minutes, then you do the exercise.
3. **Each exercise:** open its guide in [exercises/](exercises/), find the `TODO Exx` lines,
   write your answer, then check it:
   ```
   uv run python scripts/check.py E05
   ```
4. **Look at the result in the app.** Each exercise switches on a feature. Reload the page.

You do not need to finish every exercise in the room. E14, E15 and E16 are optional extensions.

## The plan

| Time | Part | Exercises |
|---|---|---|
| 0:00 | Setup and Docker | E00, E01, E02 |
| 0:45 | Connect and design | E03, E04 |
| 1:20 | CRUD: create, read, search, update, delete | E05 to E09 |
| 2:20 | Break | |
| 2:30 | Analytics and relationships | E10, E11 |
| 3:10 | Flexible data and other databases | E12, E13 |
| 3:40 | Extensions, questions | E14, E15, E16 |

## What the status words mean

| Status | Meaning | What to do |
|---|---|---|
| **To do** | the TODO is still there | open the guide and write the code |
| **Not right yet** | your code runs but gives a wrong result | read the message: it says what is wrong |
| **Waiting** | an earlier exercise or the database is not ready | finish the exercise it names first |
| **Done** | the check passed | go on |

In the app, a **Locked** card names the exercise that switches the feature on.

## Your loop for a SQL exercise

1. Read the TODO comment and the guide.
2. Try the query in a SQL shell first. It is faster to experiment there:
   ```
   docker compose exec postgres psql -U campus_app -d campusdb
   ```
3. Put the query in the file, keep the placeholders (`%s`, `%(name)s`), save.
4. If you changed a file in `sql/`, run `uv run python scripts/setup.py`.
5. Run the check. Read its message before you change anything.

## Rules that keep you safe

- Values go into placeholders, never into the SQL text. This prevents SQL injection.
- An `UPDATE` or `DELETE` without `WHERE` changes every row. The checks look for this.
- The checks and the tests never change your data. `scripts/reset.py` asks before it deletes anything.
- Your `.env` holds passwords. Do not commit it, paste it in chat or show it on a projector.

## When you are stuck

1. Read the message from `check.py` again.
2. Open the next hint in the exercise guide.
3. Look at [Troubleshooting](troubleshooting.md).
4. Ask a neighbour, then a coordinator.

If you use an AI assistant, ask it to explain, not to solve. [AGENTS.md](../AGENTS.md) tells
coding assistants to give hints first.

## Save your work

```
git switch -c my-work         # once
git add -A
git commit -m "E05: create projects"
```

To compare your answer with the original starter: `git diff main -- app/queries.py`.

## After the workshop

- Do the optional exercises.
- Answer the "Think about it" questions at the end of each guide.
- Try the playground databases you did not start: [playground/README.md](../playground/README.md).
