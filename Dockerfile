# 1. Lightweight official Python 3.13 base image
FROM python:3.13-slim

# 2. Bring in the 'uv' binary directly from Astral's official image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 3. Set the working directory inside the container
WORKDIR /app

# 4. Copy dependency files first to take advantage of Docker layer caching
COPY pyproject.toml uv.lock ./

# 5. Install third-party production dependencies into /app/.venv (frozen to uv.lock)
RUN uv sync --frozen --no-dev --no-install-project

# 6. Copy project metadata and source code, then install the project package
COPY README.md ./
COPY src/ ./src/
RUN uv sync --frozen --no-dev --no-editable

# 7. Put the virtual environment's binaries (uvicorn, python) on PATH
ENV PATH="/app/.venv/bin:$PATH"

# 8. Document the port Uvicorn listens on inside the container
EXPOSE 8000

# 9. Start FastAPI, binding to 0.0.0.0 so traffic from outside the container can reach it
CMD ["uvicorn", "cricket_tracker_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
