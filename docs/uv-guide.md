# uv guide

uv installs Python and the project's packages, and runs commands inside the project environment.

## Install

| System | Command |
|---|---|
| Windows (PowerShell) | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` |
| Linux, macOS | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| With pipx | `pipx install uv` |

Open a new terminal, then `uv --version`. Official guide: https://docs.astral.sh/uv/

## The files

| File | Meaning |
|---|---|
| `pyproject.toml` | the project and the packages it needs, with minimum versions |
| `uv.lock` | the exact version of every package, for every platform. Commit it. |
| `.python-version` | the Python version (3.12) |
| `.venv/` | the environment uv creates. Never commit it. |

## Commands

| Task | Command |
|---|---|
| Install exactly what `uv.lock` says | `uv sync --locked` |
| Also install the playground drivers | `uv sync --locked --group playground` |
| Run a command in the environment | `uv run python scripts/check.py` |
| Run the app | `uv run fastapi dev app/main.py` |
| Run the tests | `uv run pytest` |
| Run one playground demo (installs its drivers) | `uv run --group playground python playground/redis/demo.py` |
| Add a package | `uv add httpx` (changes `pyproject.toml` and `uv.lock`) |
| Remove a package | `uv remove httpx` |
| Install Python 3.12 | `uv python install 3.12` |
| See the installed packages | `uv pip list` |
| Start from a clean environment | delete `.venv`, then `uv sync --locked` |

`uv run` syncs the environment first, so you rarely need `uv sync` by hand.
You do not need to "activate" `.venv` when you use `uv run`.

## Why `--locked`

`uv sync --locked` fails if `uv.lock` does not match `pyproject.toml`, instead of quietly
changing the lock file. In a workshop that means everyone runs the same versions.
