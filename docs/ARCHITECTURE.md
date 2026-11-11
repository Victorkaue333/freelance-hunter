# Arquitetura — Freelance Hunter

## Decisão
Monólito modular leve em Python/FastAPI, frontend separado Next.js App Router, SQLite local. Estrutura plana `frontend/` e `backend/` na raiz, sem `apps/`.

```mermaid
flowchart TD
  User[Usuário local] --> UI[Next.js Dashboard]
  UI -->|REST JSON| API[FastAPI localhost]
  API --> DB[(SQLite)]
  API --> Collector[Coleta assíncrona MVP]
  Collector --> RSS[RSS/Atom autorizado]
  Collector --> HTML[HTML público autorizado]
  Collector --> Classifier[Classificação heurística]
  Classifier --> DB
```

## Responsabilidades
- `frontend/src/app`: navegação, visualização, filtros e ações.
- `frontend/src/components/ui`: botão base shadcn/ui e primitivas.
- `frontend/src/lib/api.ts`: único cliente HTTP tipado.
- `backend/app/main.py`: rotas REST e bootstrap local.
- `backend/app/models.py`: entidades SQLAlchemy.
- `backend/app/collectors`: fontes RSS/HTML; browser Playwright opcional.
- `backend/app/services`: classificação, segurança de URL e orquestração.

## Limitações deliberadas
A tarefa de coleta roda via `asyncio.create_task` dentro do servidor, não em worker resiliente. Reiniciar a API pode interromper a tarefa. Não há agendamento periódico ainda. Para operação permanente, extrair para processo worker com fila e recovery de jobs.
