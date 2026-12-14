# E01: Docker fundamentals

**Goal:** Run your first containers and see how images become containers.

**You edit:** `terminal`

**It unlocks:** Docker is ready for the databases

## Background

An **image** is a read-only package: a small file system plus the command to start.
A **container** is a running copy of an image with its own writable layer. When the container is
removed, that layer goes with it, so data that must survive goes in a **volume**.
Containers share the host's Linux kernel; on Windows, Docker Desktop runs that kernel inside WSL 2.
More: [Docker fundamentals](../docker-fundamentals.md).

## Steps

1. Start Docker Desktop (Linux: the docker service) and check that the engine answers:
   ```
   docker version
   docker info
   ```
2. Run your first container. It prints a message and exits:
   ```
   docker run --rm hello-world
   ```
3. Start a small Linux and look around. Type `exit` to leave:
   ```
   docker run --rm -it alpine sh
   cat /etc/os-release
   ls /
   exit
   ```
4. See the images on your machine and the containers that exist:
   ```
   docker image ls
   docker ps -a
   ```

## Expected result

hello-world and an alpine image are on your machine.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

Start Docker Desktop and wait until it says the engine is running.

</details>

<details><summary>Hint 2</summary>

Run: docker run --rm hello-world

</details>

<details><summary>Hint 3</summary>

Run: docker run --rm -it alpine sh  (type exit to leave)

</details>

## Check your work

```
uv run python scripts/check.py E01
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- `docker run` printed "Unable to find image locally" the first time only. Why?
- You created a file inside `alpine sh`, then exited. Where is the file now? (`--rm`)
