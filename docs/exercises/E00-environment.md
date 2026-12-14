# E00: Environment and Git

**Goal:** Clone the project and run it in a reproducible Python environment.

**You edit:** `.env`

**It unlocks:** The whole app

## Background

A **virtual environment** (`.venv`) is a folder with its own Python and packages, so this
project cannot break other projects on your laptop and the other way round. `uv.lock` lists the
exact version of every package, so everyone in the room runs the same code.
`.env` holds settings and passwords. It is in `.gitignore`, so Git never uploads it.

## Steps

1. Install Docker, uv and Git (see [Windows setup](../windows-setup.md) or [Linux setup](../linux-setup.md)).
2. Get the code and open a terminal in the `campusdb` folder:
   ```
   git clone <repository-url> campusdb
   cd campusdb
   ```
3. Create your settings file. Read the comments in it.
   ```
   Copy-Item .env.example .env     # Windows PowerShell
   cp .env.example .env            # Linux, macOS, Git Bash
   ```
4. Install Python 3.12 and the packages from `uv.lock`:
   ```
   uv sync --locked
   ```
5. Run the doctor and read every line marked FAIL or WARN:
   ```
   uv run python scripts/doctor.py
   ```
6. Save your work in Git as you go:
   ```
   git switch -c my-work
   git add -A
   git commit -m "E00: environment ready"
   ```

## Expected result

This check passes when Python 3.12 runs in .venv and .env exists.

## Hints

Open one hint at a time. Try again after each one.

<details><summary>Hint 1</summary>

Run 'uv sync --locked' in the campusdb folder.

</details>

<details><summary>Hint 2</summary>

Copy the settings: Copy-Item .env.example .env

</details>

<details><summary>Hint 3</summary>

Start every Python command with 'uv run'.

</details>

## Check your work

```
uv run python scripts/check.py E00
```

Or press **Verify** on the Workshop Progress page.

## Think about it

- What would go wrong if two projects on one laptop needed different FastAPI versions without virtual environments?
- Why is `.env` not committed, while `.env.example` is?
