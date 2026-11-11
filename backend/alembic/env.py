from alembic import context
import app.models  # noqa: F401  registra as tabelas em Base.metadata
from app.db import Base, engine

# Mesmo engine da API: DATABASE_URL controla aplicação e migrações.
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
