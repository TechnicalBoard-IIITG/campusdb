# Docker and Compose cheat sheet

Run Compose commands in the `campusdb` folder.

## Everyday

| Task | Command |
|---|---|
| Start PostgreSQL | `docker compose up -d` |
| Start one optional service | `docker compose up -d mongodb` |
| What runs, and is it healthy? | `docker compose ps` |
| Follow a log | `docker compose logs -f postgres` (Ctrl+C to stop following) |
| Last 50 log lines | `docker compose logs --tail 50 postgres` |
| SQL shell | `docker compose exec postgres psql -U campus_app -d campusdb` |
| Shell inside a container | `docker compose exec postgres bash` |
| Stop, keep everything | `docker compose stop` |
| Start again | `docker compose start` |
| Restart one service | `docker compose restart postgres` |
| Remove containers, keep data | `docker compose down` |

## Looking around

| Task | Command |
|---|---|
| Engine running? | `docker info` |
| Images | `docker image ls` |
| All containers | `docker ps -a` |
| Volumes | `docker volume ls` |
| Details of a container | `docker inspect campusdb-postgres-1` |
| Memory and CPU use | `docker stats` (Ctrl+C to stop) |
| Disk use | `docker system df` |
| Is the Compose file valid? | `docker compose config --quiet` |

## Running containers by hand (E01)

| Task | Command |
|---|---|
| Run and remove when done | `docker run --rm hello-world` |
| Interactive shell | `docker run --rm -it alpine sh` |
| Download an image | `docker pull postgres:17.12` |

## Practice database (E02)

```
docker compose -f practice/compose.practice.yaml config
docker compose -f practice/compose.practice.yaml up -d
docker compose -f practice/compose.practice.yaml exec postgres-practice psql -U practice
docker compose -f practice/compose.practice.yaml down
```

## App container (E16)

```
docker compose -f compose.yaml -f compose.app.yaml up -d --build app
docker compose -f compose.yaml -f compose.app.yaml logs -f app
docker compose -f compose.yaml -f compose.app.yaml stop app
```

## Commands that delete data

Only use these when you mean it.

| Command | Deletes |
|---|---|
| `docker compose down -v` | the containers **and the CampusDB volumes (all database data)** |
| `docker volume rm campusdb_postgres-data` | the PostgreSQL data |
| `docker system prune` | stopped containers, unused networks, dangling images and build cache, for **every** project |
| `docker system prune -a --volumes` | almost everything Docker stores, for every project |

To start PostgreSQL from zero (for example after changing passwords in `.env`):

```
docker compose down
docker volume rm campusdb_postgres-data
docker compose up -d
uv run python scripts/setup.py
```
