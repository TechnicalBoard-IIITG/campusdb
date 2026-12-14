# Linux setup

These steps are for Ubuntu and Debian. On other distributions, use the official Docker guide
for your distribution: https://docs.docker.com/engine/install/

## 1. Docker Engine and the Compose plugin

Docker's own repository has current versions (the `docker.io` package of the distribution can be old).
Follow https://docs.docker.com/engine/install/ubuntu/ — in short:

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
  https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Let your user run Docker without sudo, then **log out and in again**:

```bash
sudo usermod -aG docker $USER
```

Members of the `docker` group can control the Docker engine, which is the same as root access.
That is normal on your own laptop; think twice on a shared machine.

Check:

```bash
docker version
docker compose version
docker run --rm hello-world
```

Docker Desktop for Linux also exists; either works for this workshop.

## 2. Git and uv

```bash
sudo apt-get install -y git
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Open a new terminal, then `uv --version`.

## 3. The project

```bash
git clone <repository-url> campusdb
cd campusdb
cp .env.example .env
uv sync --locked
uv run python scripts/doctor.py
docker compose up -d
uv run python scripts/setup.py
uv run fastapi dev app/main.py
```

Open http://127.0.0.1:8000.

## Common Linux problems

| Problem | Fix |
|---|---|
| `permission denied ... docker.sock` | you are not in the `docker` group yet: `usermod` above, then log out and in |
| Port 5432 is already used | a system PostgreSQL runs: set `POSTGRES_PORT=5433` and `DB_PORT=5433` in `.env` |
| `docker compose` is unknown, `docker-compose` works | install `docker-compose-plugin` (Compose v2) |
| Init script fails with `\r` errors | the file got Windows line endings: `git checkout -- infrastructure/` |
