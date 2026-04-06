FROM python:3.11-slim
WORKDIR /app

COPY backend/pyproject.toml ./pyproject.toml
COPY backend/app/ ./app/

RUN pip install --no-cache-dir \
    "fastapi>=0.111.0" \
    "uvicorn[standard]>=0.30.0" \
    "aiosqlite>=0.20.0" \
    "pydantic-settings>=2.0.0" \
    "loguru>=0.7.0" \
    "python-multipart>=0.0.9" \
    "httpx>=0.27.0"

RUN mkdir -p /app/data && \
    useradd -m appuser && \
    chown -R appuser /app

USER appuser
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
