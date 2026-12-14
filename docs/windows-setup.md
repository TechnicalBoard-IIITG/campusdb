# Windows setup

Do this **before** the workshop. It takes 30 to 60 minutes, and Docker Desktop needs a restart.
These steps are for Windows 10 (22H2) and Windows 11, 64-bit. If an installer looks different
from what is written here, follow the installer and the official documentation linked below.

## 1. Check your laptop

| Need | How to check |
|---|---|
| Windows 10 22H2 or Windows 11, 64-bit | Settings > System > About |
| 8 GB RAM or more | Settings > System > About |
| 10 GB free disk space | File Explorer > This PC |
| Virtualization switched on | Task Manager > Performance > CPU: "Virtualization: Enabled" |
| Administrator rights | needed to install WSL and Docker Desktop |

If Virtualization says **Disabled**, switch on Intel VT-x or AMD-V (SVM) in the BIOS/UEFI settings.
The key to open them (F2, F10, Del) depends on the laptop maker.

## 2. WSL 2

Docker Desktop runs Linux containers inside WSL 2 (Windows Subsystem for Linux).
Open **PowerShell as Administrator** and run:

```powershell
wsl --install
```

Restart when it asks. Then, in a normal PowerShell:

```powershell
wsl --status
wsl --update
```

`wsl --status` must show default version 2. Official guide: https://learn.microsoft.com/windows/wsl/install

## 3. Docker Desktop

1. Download Docker Desktop from https://docs.docker.com/desktop/setup/install/windows-install/
   or run `winget install -e --id Docker.DockerDesktop`.
2. In the installer, keep **Use WSL 2 instead of Hyper-V** selected.
3. Start Docker Desktop and accept the agreement. You do not need to sign in.
4. Wait until the bottom-left corner says **Engine running**.
5. In PowerShell:
   ```powershell
   docker version
   docker run --rm hello-world
   ```

**Licence:** Docker Desktop is free for personal use, education, non-commercial open-source projects
and small businesses. Larger companies need a paid subscription. Using it for this workshop as a
student is free. Check the current terms at https://docs.docker.com/subscription/desktop-license/

**Memory:** Settings > Resources shows how much memory WSL 2 may use. PostgreSQL alone needs little;
all optional databases together need about 4 GB.

## 4. Git

```powershell
winget install -e --id Git.Git
```

Close and reopen PowerShell, then set your name once:

```powershell
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

The repository has a `.gitattributes` file that keeps Linux line endings (LF) in scripts that
run inside containers. You do not need to change `core.autocrlf`.

## 5. uv

uv installs Python 3.12 for this project, so you do not need to install Python yourself.

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Close and reopen PowerShell, then:

```powershell
uv --version
```

Official guide: https://docs.astral.sh/uv/getting-started/installation/

## 6. The project

```powershell
cd $HOME
git clone <repository-url> campusdb
cd campusdb
Copy-Item .env.example .env
uv sync --locked
uv run python scripts/doctor.py
docker compose up -d
uv run python scripts/setup.py
uv run fastapi dev app/main.py
```

Open http://127.0.0.1:8000. Keep the folder in your Windows home (for example `C:\Users\you\campusdb`);
there is no need to work inside the WSL file system for this workshop.

## Common Windows problems

| Problem | Fix |
|---|---|
| `docker` is not recognized | Docker Desktop is not installed or PowerShell was open before the install: reopen it |
| "Docker Desktop is starting" for minutes | restart Docker Desktop; then `wsl --shutdown` and start it again |
| "WSL 2 installation is incomplete" | `wsl --update` in an administrator PowerShell, then restart |
| `uv` is not recognized | close and reopen PowerShell |
| Port 5432 is already used | a PostgreSQL is installed on Windows: set `POSTGRES_PORT=5433` and `DB_PORT=5433` in `.env` |
| Scripts are blocked by execution policy | use the exact uv install command above; it bypasses the policy for that one command |
| Antivirus slows `uv sync` | wait, or add the project folder to the exclusions if your rules allow it |

More: [troubleshooting.md](troubleshooting.md).
