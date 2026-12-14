# E16: Containerize the backend (optional)

**Goal:** Package the backend in a Docker image and run it next to PostgreSQL.

**You edit:** `Dockerfile`, `WORKDIR, COPY and USER instructions`

**It unlocks:** CampusDB at http://127.0.0.1:8001

## Background

A Dockerfile builds an image layer by layer, and Docker reuses (caches) every layer whose inputs did not
change. Copy `pyproject.toml` and `uv.lock` and install the packages **before** copying the code: then
a code change does not reinstall the packages. Run the server as a normal user, not root.
Inside the Compose network the app reaches PostgreSQL at `postgres:5432`: `localhost` in a container means
the container itself.

## Steps

1. Read the `Dockerfile` and finish the TODO lines.
2. Build and start the app container next to PostgreSQL:
   ```
   docker compose -f compose.yaml -f compose.app.yaml up -d --build app
   docker compose -f compose.yaml -f compose.app.yaml logs -f app
   ```
3. Open http://127.0.0.1:8001 (the container) while your own backend still runs on 8000.
4. Change one line in `app/`, build again, and watch which steps say `CACHED`.

## The code you start with

In `Dockerfile`:

```dockerfile
# TODO E16: Set the working folder to /app.

# TODO E16: Copy pyproject.toml, uv.lock and .python-version into it, then install the
# dependencies (but not the project itself) with:
# RUN uv sync --locked --no-dev --no-install-project
# Why copy these files BEFORE the code? Think about the build cache.

# TODO E16: Copy the folders the app needs at run time: app, frontend and sql.

# TODO E16: Create a user called campus and switch to it, so the server does not run as root.
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

docker compose -f compose.yaml -f compose.app.yaml up -d --build app serves port 8001.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

WORKDIR sets the folder for the instructions after it.

</details>

<details><summary>Hint 2</summary>

Copy pyproject.toml and uv.lock before the code, so the dependency layer is cached.

</details>

<details><summary>Hint 3</summary>

USER switches away from root for everything that follows.

</details>

## Check your work

```
uv run python scripts/check.py E16
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- Why does `compose.app.yaml` set `DB_HOST: postgres`?
- What is in `.dockerignore`, and why must `.env` be there?
