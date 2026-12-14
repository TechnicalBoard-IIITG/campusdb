# E02: Database infrastructure with Compose

**Goal:** Start PostgreSQL with Docker Compose and write a Compose service yourself.

**You edit:** `practice/compose.practice.yaml`, `services.postgres-practice`

**It unlocks:** A second PostgreSQL you control

## Background

Compose describes a set of containers in one YAML file, so one command starts them all with the
same settings every time. A **port mapping** `"127.0.0.1:5433:5432"` means: connections to port 5433
on your laptop (from this laptop only) go to port 5432 in the container. A **named volume** keeps the
database files when the container is removed. More: [Compose guide](../docker-compose.md).

## Steps

1. Start the main database and look at its state:
   ```
   docker compose up -d
   docker compose ps
   docker compose logs postgres
   ```
   Wait until `docker compose ps` shows `healthy`.
2. Open `compose.yaml` and find the `postgres` service: its `image`, `ports`, `volumes` and `healthcheck`.
3. Now write a service yourself. Open `practice/compose.practice.yaml` and finish the TODO lines.
4. Ask Compose to read your file. It prints the full result, or the line with the mistake:
   ```
   docker compose -f practice/compose.practice.yaml config
   ```
5. Start it and connect:
   ```
   docker compose -f practice/compose.practice.yaml up -d
   docker compose -f practice/compose.practice.yaml exec postgres-practice psql -U practice
   ```
6. Stop it when the check passes (the data stays in the volume):
   ```
   docker compose -f practice/compose.practice.yaml down
   ```

## The code you start with

In `practice/compose.practice.yaml`:

```yaml
# TODO E02: Publish the container's port 5432 on port 5433 of your laptop,
# on 127.0.0.1 only. (5432 is already used by the main database.)
# ports:
#   - "...:...:..."
# TODO E02: Keep the data in a named volume called practice-data, mounted at
# /var/lib/postgresql/data. Remember to declare the volume at the bottom of the file too.
# volumes:
#   - ...
```

In `practice/compose.practice.yaml`:

```yaml
# TODO E02: declare the named volume here.
# volumes:
#   ...
```

Replace the `TODO` lines. Keep the parts that are already there.

## Expected result

The practice service maps 127.0.0.1:5433 to 5432 and stores data in practice-data.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

A port mapping is written host_ip:host_port:container_port, in quotes.

</details>

<details><summary>Hint 2</summary>

A volume line is volume_name:/path/in/container.

</details>

<details><summary>Hint 3</summary>

PostgreSQL 17 keeps its data in /var/lib/postgresql/data.

</details>

## Check your work

```
uv run python scripts/check.py E02
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- Why does the practice database use host port 5433 and not 5432?
- What would happen to the data with `down`? With `down -v`?
