# Docker fundamentals

## The problem Docker solves

"It works on my laptop" happens because every laptop has different versions of everything.
Docker packages a program **with** the exact system files it needs, so it runs the same way
on every machine.

## The words

| Word | Meaning | CampusDB example |
|---|---|---|
| **Image** | a read-only package: files plus the command to start | `postgres:17.12` |
| **Tag** | the version label after the colon | `17.12` |
| **Registry** | a server that stores images | Docker Hub |
| **Container** | a running (or stopped) copy of an image, with its own writable layer | `campusdb-postgres-1` |
| **Volume** | storage managed by Docker that outlives containers | `campusdb_postgres-data` |
| **Bind mount** | a folder of your laptop shown inside a container | `./infrastructure/postgres/init` |
| **Port mapping** | a door from your laptop into a container | `127.0.0.1:5432 -> 5432` |
| **Network** | lets containers find each other by name | `postgres` resolves to the database container |

## Image vs container

An image is like a class; a container is like an object made from it. You can start many
containers from one image. Removing a container deletes its writable layer, **not** the image
and **not** its volumes.

```
image  postgres:17.12  --docker run-->  container  (+ writable layer)
                                              |
                                              +-- volume postgres-data  (survives removal)
```

## Containers are not virtual machines

A virtual machine runs a whole operating system with its own kernel. A container is a normal
process that the Linux kernel isolates: it sees its own files, network and process list, but it
shares the host's kernel. That is why containers start in about a second.
On Windows and macOS, Docker Desktop runs one small Linux VM (WSL 2 on Windows) and all
containers share its kernel.

## Data: why volumes

The database writes its files to `/var/lib/postgresql/data` in the container. Without a volume
those files live in the container's writable layer and disappear with the container.
With `postgres-data:/var/lib/postgresql/data` they live in a volume that Docker keeps until you
delete it on purpose (`docker volume rm` or `docker compose down -v`).

## Ports: why 127.0.0.1

`"5432:5432"` publishes the port on **every** network interface: anyone on the same Wi-Fi could
try to log in to your database. `"127.0.0.1:5432:5432"` publishes it only for your own laptop.
CampusDB uses `127.0.0.1` everywhere.

## Layers and the build cache

An image is built in layers, one per Dockerfile instruction. When you build again, Docker reuses
every layer whose inputs have not changed. Put things that rarely change (the package list) before
things that change often (your code). Exercise E16 uses this.

## Next

- [Docker Compose](docker-compose.md): many containers from one file.
- [Docker cheat sheet](docker-cheatsheet.md).
