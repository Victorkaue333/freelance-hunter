FROM python:3.12-slim
WORKDIR /app
COPY backend/pyproject.toml ./
COPY backend/app ./app
COPY backend/alembic.ini ./
COPY backend/alembic ./alembic
RUN pip install --no-cache-dir .
ENV DATABASE_URL=sqlite:////data/freelance.db
VOLUME ["/data"]
EXPOSE 8000
# Migra o esquema antes de servir; volume novo nasce já versionado.
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
