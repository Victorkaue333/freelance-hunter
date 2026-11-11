# Banco de dados

Padrão: SQLite local + SQLAlchemy 2. Esquema versionado com Alembic (`backend/alembic/`); a mesma variável `DATABASE_URL` define o banco da API e das migrações.

## Migrações

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
alembic upgrade head                      # banco novo ou atualização
alembic revision --autogenerate -m "..."  # após alterar models.py
```

O `create_all` no boot da API continua apenas como bootstrap local e de testes: cria tabelas ausentes, mas **não altera** tabelas existentes. Banco já criado pelo `create_all` (sem tabela `alembic_version`), uma única vez: se já existe a tabela `profiles`, rode `alembic stamp head`; se não existe mas `opportunities` tem a coluna `score_reasons`, rode `alembic stamp 0002` e depois `alembic upgrade head`; se não tem `score_reasons` (banco anterior à `0002`), rode `alembic stamp 0001` e depois `alembic upgrade head`. Faça backup do arquivo `.db` antes de migrar.

- `sources`: id, name, url UNIQUE, kind, enabled, created_at.
- `opportunities`: id, source_id FK, url UNIQUE, title, description, published_at, collected_at, technologies, budget, score, score_reasons (motivos do score separados por `; `, com os pontos de cada um), hiring_status, contact_status, remote_status, country, favorite, dismissed, notes.
- `collection_runs`: id, status, started_at, finished_at, found, added, errors.
- `applications`: id, opportunity_id FK UNIQUE, status, amount, notes, updated_at.
- `profiles` (migração `0003`): linha única `id="default"`; technologies (minúsculas, separadas por vírgula), countries (códigos ISO-2 separados por vírgula), cv_text (texto extraído do último currículo enviado; dado pessoal, só local), updated_at. Salvar o perfil reclassifica as oportunidades; a coleta lê o perfil uma vez por execução.

A classificação `contact_status=unverified` é intencional. O campo `free` pode ser definido somente por revisão manual.

Próxima revisão: índices de texto, score versionado, canonicalização segura entre feeds e tabela de evidências.
