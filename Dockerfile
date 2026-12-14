# Exercise E16 (optional): package the CampusDB backend in an image.
#
#   docker compose -f compose.yaml -f compose.app.yaml up -d --build app
#   then open http://127.0.0.1:8001

FROM python:3.12-slim

# uv installs the exact versions from uv.lock.
RUN pip install --no-cache-dir uv==0.13.15

ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never \
    UV_COMPILE_BYTECODE=1 \
    PYTHONUNBUFFERED=1

# TODO E16: Set the working folder to /app.

# TODO E16: Copy pyproject.toml, uv.lock and .python-version into it, then install the
# dependencies (but not the project itself) with:
# RUN uv sync --locked --no-dev --no-install-project
# Why copy these files BEFORE the code? Think about the build cache.

# TODO E16: Copy the folders the app needs at run time: app, frontend and sql.

# TODO E16: Create a user called campus and switch to it, so the server does not run as root.

EXPOSE 8000
CMD ["/opt/venv/bin/fastapi", "run", "app/main.py", "--host", "0.0.0.0", "--port", "8000"]
