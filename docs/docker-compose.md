# Docker Compose in CampusDB

`compose.yaml` describes every database container. One command starts them with the same
settings every time:

```
docker compose up -d            # PostgreSQL only
docker compose up -d redis      # one optional service
docker compose --profile "*" up -d   # everything
```

## Reading a service

```yaml
postgres:
  image: postgres:17.12                       # exact version: everyone runs the same database
  environment:
    POSTGRES_PASSWORD: ${POSTGRES_ADMIN_PASSWORD:?Set POSTGRES_ADMIN_PASSWORD in .env}
  ports:
    - "127.0.0.1:${POSTGRES_PORT:-5432}:5432" # laptop-only door to the container
  volumes:
    - postgres-data:/var/lib/postgresql/data  # named volume: the data survives
    - ./infrastructure/postgres/init:/docker-entrypoint-initdb.d:ro   # first-start scripts, read-only
  healthcheck:
    test: ["CMD-SHELL", "pg_isready ..."]     # "healthy" only when it accepts connections
```

- `${NAME:-default}` takes the value from `.env`, or the default.
- `${NAME:?message}` stops with the message if the value is missing. Compose reads `.env` in the
  project folder by itself.
- `:ro` makes a mount read-only inside the container.

## Profiles

Services with `profiles:` start only when you name them or their profile. CampusDB needs only
PostgreSQL, so everything else has a profile:

| Profile | Service | Memory (about) |
|---|---|---|
| (none) | postgres | 100 MB |
| `document` | mongodb | 300 MB |
| `cache` | redis | 20 MB |
| `graph` | neo4j | 1 GB |
| `vector` | qdrant | 100 MB |
| `tools` | pgadmin | 300 MB |

## The first start is special

The official PostgreSQL and MongoDB images run the scripts in `/docker-entrypoint-initdb.d`
**only when the data volume is empty**. `infrastructure/postgres/init/01-campusdb.sh` creates the
app user, the app database and the test database there. If you change the passwords in `.env`
after the first start, the database still has the old ones; see [troubleshooting](troubleshooting.md).

## Why these versions

| Image | Version | Reason |
|---|---|---|
| postgres | 17.12 | a current major version with a stable data layout; PostgreSQL 18 images keep data under a different path (`/var/lib/postgresql`), so the mount here would need to change |
| mongo | 8.0.40 | current long-term 8.0 series |
| redis | 8.12.2 | current stable |
| neo4j | 5.26.35-community | 5.26 is the long-term-support line of Neo4j 5; Community edition is free |
| qdrant/qdrant | v1.20.3 | current stable |
| dpage/pgadmin4 | 9.20 | current stable |

Pinned tags mean the workshop does not change under you when a new version is released.
Instructors update them on purpose, test, and commit.

## Two Compose files together (E16)

```
docker compose -f compose.yaml -f compose.app.yaml up -d --build app
```

Compose merges the files. `compose.app.yaml` adds the `app` service, which joins the same network
and reaches the database at `postgres:5432`.

## Useful checks

```
docker compose config          # the merged file with .env values filled in (shows passwords!)
docker compose config --quiet  # only checks that the file is valid
docker compose ps              # state and health
docker compose logs -f postgres
```
