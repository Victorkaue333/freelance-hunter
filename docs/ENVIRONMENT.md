# Variáveis de ambiente

`frontend/.env.local`: `NEXT_PUBLIC_API_URL` — URL pública local da API; não inclui segredo.

`backend`:
- `DATABASE_URL` — string SQLite ou PostgreSQL SQLAlchemy (opcional).
- `CORS_ORIGINS` — lista de origens de front permitidas; padrão `http://localhost:3100`.

Nunca copiar chaves secretas para variáveis `NEXT_PUBLIC_*`.
