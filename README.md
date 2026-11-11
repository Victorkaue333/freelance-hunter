<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/webp/logo-horizontal-white-text-01.webp">
    <img src="assets/webp/logo-horizontal-dark-text-02.webp" alt="Freelance Hunter" width="340">
  </picture>
</p>

# 🔎 Freelance Hunter — radar local de anúncios públicos de contratação freelancer

![Status](https://img.shields.io/badge/status-MVP%20local-blue?style=flat)
![Next.js](https://img.shields.io/badge/Next.js-15-black?style=flat&logo=nextdotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-estrito-3178C6?style=flat&logo=typescript&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=flat&logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-local-003B57?style=flat&logo=sqlite&logoColor=white)
![Alembic](https://img.shields.io/badge/Alembic-migra%C3%A7%C3%B5es-6BA81E?style=flat)
![Docker](https://img.shields.io/badge/Docker-compose-2496ED?style=flat&logo=docker&logoColor=white)
![Idioma](https://img.shields.io/badge/idioma-pt--BR-green?style=flat)
![Licença](https://img.shields.io/badge/licen%C3%A7a-a%20definir-lightgrey?style=flat)

> 🧭 Dashboard Next.js + API Python/FastAPI que coleta **anúncios públicos** de contratação freelancer em fontes RSS/Atom e HTML **autorizadas**, guarda o link original, pontua cada anúncio e deixa o contato como `unverified` até revisão humana.
> **Não** compra créditos, **não** acessa contas privadas, **não** envia candidaturas e **não** garante que o contato do anúncio seja gratuito.

**Contexto:** documentos canônicos em [`docs/PRD.md`](docs/PRD.md) e [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md); regras de agentes em [`AGENTS.md`](AGENTS.md) e [`CLAUDE.md`](CLAUDE.md).

**📅 Estágio:** MVP local, usuário único, sem autenticação. Existem: painel com 5 telas (Visão geral, Oportunidades, Fontes de coleta, Propostas, Perfil), API REST `/api/v1`, coletores RSS/Atom, HTML genérico e Reddit (API oficial), classificação heurística com `score` 0–100 e `score_reasons`, perfil com tecnologias e países de interesse, upload de currículo PDF/DOCX, modo escuro, fonte Reddit via API oficial, migrações Alembic `0001`, `0002` e `0003_profiles`, exportação CSV, Docker Compose e 21 testes pytest em `backend/tests`. **Não existem:** agendamento ou worker de coleta, autenticação, testes E2E, adaptadores por fonte (além do Reddit) e nenhuma fonte pré-cadastrada. O coletor Playwright existe em `backend/app/collectors/browser.py`, mas não está ligado ao fluxo de coleta.

---

## 🧭 Visão geral

| Produto / Área | O que é | Status |
|---|---|---|
| Painel web | Next.js App Router: Visão geral, Oportunidades, Fontes de coleta, Propostas, Perfil; filtros locais e painel lateral de detalhes | ✅ |
| API REST | FastAPI em `127.0.0.1:8000/api/v1`, Swagger em `/docs` | ✅ |
| Coletor RSS/Atom | `backend/app/collectors/rss.py` (httpx + feedparser) | ✅ |
| Coletor HTML genérico | `backend/app/collectors/html.py` (httpx + BeautifulSoup); requer adaptação por site | ✅ |
| Coletor Reddit | `backend/app/collectors/reddit.py`, API oficial com OAuth app-only; exige `REDDIT_CLIENT_ID`/`REDDIT_CLIENT_SECRET` | ✅ |
| Coletor Playwright | `backend/app/collectors/browser.py`, extra opcional `playwright` | 📝 não conectado |
| Classificação | Heurística (palavras-chave, sem IA): contratação, tecnologias, orçamento, remoto, score explicável | ✅ |
| Contato | Sempre `unverified` na coleta; `free` só por revisão manual | ✅ |
| Propostas e CSV | Registro de interesse por oportunidade e `GET /exports/opportunities.csv` | ✅ |
| Perfil | Tecnologias e países de interesse; reavaliação das oportunidades ao salvar (`backend/app/services/skills.py`) | ✅ |
| Upload de currículo | PDF/DOCX até 5 MB; o texto fica local e sugere tecnologias | ✅ |
| Modo escuro | Botão na sidebar, preferência em localStorage | ✅ |
| Esquema versionado | Alembic `0001_esquema_inicial`, `0002_score_reasons`, `0003_profiles` | ✅ |
| Docker | `docker/docker-compose.yml` com backend + frontend | ✅ |
| Agendamento / worker | Coleta só manual (`POST /collections`) | 📝 não existe |
| Autenticação | Ausente por decisão (ADR-008, apenas loopback) | 📝 não existe |
| Testes E2E | Planejados no roadmap | 📝 não existe |

---

## ✅ Pré-requisitos

| Ferramenta | Versão | Para quê | Verificar |
|---|---|---|---|
| Python | 3.11+ (`requires-python = ">=3.11"`; imagem Docker usa 3.12) | API, coletores, testes | `py --version` |
| Node.js | 20+ (imagem Docker usa `node:20-alpine`) | Painel Next.js | `node --version` |
| npm | o que acompanha o Node | Dependências e scripts do frontend | `npm --version` |
| Windows PowerShell | 5.1+ | Scripts em `scripts/` | `$PSVersionTable.PSVersion` |
| Docker + Compose | opcional | Subir tudo em contêineres | `docker compose version` |

---

## 🏗️ Arquitetura

```text
┌──────────────┐  HTTP :3100   ┌──────────────────────┐
│  Navegador   │──────────────▶│ Next.js (frontend/)  │
│  (localhost) │               └──────────────────────┘
│              │  REST JSON :8000/api/v1 (CORS)
│              │──────────────▶┌──────────────────────┐   SQLAlchemy   ┌──────────────────────┐
└──────────────┘               │ FastAPI (backend/)   │───────────────▶│ SQLite               │
                               │ rotas + classifier   │                │ backend/data/        │
                               └──────────┬───────────┘                │ freelance.db         │
                                          │ asyncio.create_task        └──────────────────────┘
                                          ▼
                               ┌──────────────────────┐   HTTPS (httpx)   ┌──────────────────────┐
                               │ Coletores RSS / HTML │──────────────────▶│ Fontes públicas      │
                               │ backend/app/collect. │  sem redirects    │ autorizadas          │
                               └──────────────────────┘                   └──────────────────────┘
```

### 🔗 Como os componentes se comunicam

| De → Para | Protocolo / mecanismo |
|---|---|
| Navegador → Next.js | HTTP em `http://localhost:3100` |
| Navegador → FastAPI | `fetch` REST JSON a partir de `frontend/src/lib/api.ts`, base em `NEXT_PUBLIC_API_URL`; liberado por `CORS_ORIGINS` |
| FastAPI → SQLite | SQLAlchemy 2, URL em `DATABASE_URL` (padrão `backend/data/freelance.db`) |
| FastAPI → coletores | `POST /collections` cria a execução e dispara `asyncio.create_task` no mesmo processo |
| Coletores → fontes | `httpx` HTTPS, `follow_redirects=False`, após `validate_source_url` (só HTTPS público na porta 443); o coletor Reddit usa `oauth.reddit.com` com bearer token |
| Coletores → classificador | `classify()` em `backend/app/services/classifier.py` antes de gravar |
| Alembic → SQLite | `alembic upgrade head`, mesma `DATABASE_URL` da API |

### Diagramas

```mermaid
flowchart TD
  User[Usuário local] --> UI[Next.js Dashboard :3100]
  UI -->|REST JSON /api/v1| API[FastAPI 127.0.0.1:8000]
  API --> DB[(SQLite)]
  API --> Collector[Coleta assíncrona no processo]
  Collector --> RSS[RSS/Atom autorizado]
  Collector --> HTML[HTML público autorizado]
  Collector --> Classifier[Classificação heurística + score_reasons]
  Classifier --> DB
```

```mermaid
sequenceDiagram
  participant U as Usuário
  participant W as Next.js
  participant A as FastAPI
  participant C as Coletor
  participant F as Fonte autorizada
  participant D as SQLite
  U->>W: Clica "Coletar agora"
  W->>A: POST /api/v1/collections
  A->>D: Cria collection_run (running)
  A-->>W: 202 + execução
  A->>C: asyncio.create_task
  loop Cada fonte habilitada
    C->>C: validate_source_url
    C->>F: GET HTTPS (sem redirects)
    F-->>C: RSS ou HTML
    C->>C: classify() → score + score_reasons
    C->>D: Grava oportunidades com URL nova
  end
  C->>D: status completed / completed_with_errors / failed
  W->>A: GET /api/v1/collections
  A-->>W: Histórico com found, added, errors
```

---

## 🧱 Stack

- 🎨 **Web:** Next.js 15 (App Router), React 19, TypeScript estrito, Tailwind CSS 3, base shadcn/ui (`frontend/src/components/ui/button.tsx`), ícones `lucide-react`.
- ⚙️ **API:** FastAPI + Uvicorn, Pydantic 2, CORS restrito a `GET`, `POST`, `PATCH`, `PUT`.
- 🐍 **Coletores:** `httpx`, `feedparser`, `beautifulsoup4`; Playwright como extra opcional (`pip install -e '.[playwright]'`). Upload do currículo: `pypdf`, `python-docx`, `python-multipart`.
- 🗄️ **Dados:** SQLite + SQLAlchemy 2; migrações Alembic em `backend/alembic/versions/`.
- 🔐 **Segurança:** só URLs HTTPS públicas, bloqueio de loopback/IP privado, sem redirects, sem autenticação (uso exclusivo em localhost).
- 🐳 **Operação:** scripts PowerShell em `scripts/`, Dockerfiles e compose em `docker/`, `.dockerignore` na raiz.
- 🧰 **Qualidade:** pytest (21 testes), `tsc --noEmit` (`npm run typecheck`), `next build`; Ruff configurado em `backend/pyproject.toml`.

---

## 📂 Estrutura de pastas

```text
freelance-hunter/
├── assets/
│   ├── *.png                      # originais das logos
│   └── webp/                      # logos convertidas + README.md
├── backend/
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/              # 0001_esquema_inicial, 0002_score_reasons, 0003_profiles
│   ├── alembic.ini
│   ├── app/
│   │   ├── collectors/            # rss.py, html.py, reddit.py, browser.py (opcional)
│   │   ├── services/              # classifier.py, collector.py, skills.py
│   │   ├── db.py
│   │   ├── main.py                # rotas /api/v1
│   │   ├── models.py
│   │   └── schemas.py
│   ├── tests/                     # test_api, test_classifier, test_migrations, test_profile, test_cv_upload, test_reddit, test_rss
│   └── pyproject.toml
├── docker/
│   ├── backend.Dockerfile
│   ├── frontend.Dockerfile
│   └── docker-compose.yml
├── docs/                          # PRD, arquitetura, API, banco, decisões...
├── frontend/
│   ├── public/                    # logo.webp, logo-dark.webp
│   ├── src/
│   │   ├── app/                   # layout.tsx, page.tsx, globals.css, icon.png (favicon)
│   │   ├── components/ui/         # button.tsx
│   │   └── lib/                   # api.ts, utils.ts
│   ├── .env.local.example
│   └── package.json
├── scripts/                       # start-backend.ps1, start-frontend.ps1
├── .dockerignore
├── .env.example
├── AGENTS.md
├── CHANGELOG.md
└── CLAUDE.md
```

Sem pasta `apps/`: `frontend/` e `backend/` ficam direto na raiz (ADR-009).

---

## ⚙️ Setup local

O frontend usa a porta **3100** (`next dev -p 3100`) para não colidir com outro projeto local na 3000. A API usa **127.0.0.1:8000**.

1. Abra a pasta `freelance-hunter` no VS Code com dois terminais PowerShell.
2. Terminal 1, API (cria `.venv`, instala `.[dev]`, roda `alembic upgrade head` e sobe o Uvicorn com `--reload`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\start-backend.ps1
   ```
3. Terminal 2, painel (copia `.env.local.example` para `.env.local` se faltar, roda `npm install` se faltar `node_modules`, depois `npm run dev`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\start-frontend.ps1
   ```
4. Acesse `http://localhost:3100`. API: `http://127.0.0.1:8000/docs`.
5. Em **Fontes de coleta** > **Nova fonte**, cadastre um feed HTTPS público que permita consulta automatizada e clique **Coletar agora**.

**Alternativa manual:**

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e '.[dev]'
alembic upgrade head
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

```powershell
cd frontend
copy .env.local.example .env.local
npm install
npm run dev
```

**Alternativa Docker:**

```powershell
docker compose -f docker/docker-compose.yml up --build
```

Sobe backend em `http://127.0.0.1:8000` (roda `alembic upgrade head` antes de servir) e frontend em `http://localhost:3100` (build de produção, `npm run start`). O SQLite fica no volume `data` (`/data/freelance.db`). Pare os servidores locais antes: as portas são as mesmas.

**Variáveis de ambiente** (detalhes em [`docs/ENVIRONMENT.md`](docs/ENVIRONMENT.md)):

| Variável | Onde | Padrão |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `frontend/.env.local` | `http://127.0.0.1:8000/api/v1` |
| `DATABASE_URL` | backend (API e Alembic) | `sqlite:///` em `backend/data/freelance.db` |
| `CORS_ORIGINS` | backend | `http://localhost:3100` |
| `REDDIT_CLIENT_ID` | `backend/.env` | vazio (obrigatório só para fontes `reddit`) |
| `REDDIT_CLIENT_SECRET` | `backend/.env` | vazio (obrigatório só para fontes `reddit`) |
| `REDDIT_USER_AGENT` | `backend/.env` | `windows:freelance-hunter:0.1 (uso pessoal local)` |

O backend carrega `backend/.env` e, em seguida, o `.env` da raiz, ao iniciar (`backend/app/db.py`). Reinicie a API após editar qualquer `.env`.

`.env.example` também lista `COLLECTION_INTERVAL_MINUTES`, mas o código ainda não lê essa variável (não há agendamento).

---

## 📋 Comandos úteis

| Portão | Ferramenta | O que cobre |
|---|---|---|
| `python -m pytest -q` (em `backend/`) | pytest | API, classificador, migrações, perfil, upload de currículo, Reddit e RSS (21 testes) |
| `npm run typecheck` (em `frontend/`) | `tsc --noEmit` | Tipagem estrita do painel |
| `npm run build` (em `frontend/`) | `next build` | Build de produção do Next.js |
| `alembic upgrade head` (em `backend/`) | Alembic | Aplica `0001`, `0002` e `0003` no banco de `DATABASE_URL` |
| `docker compose -f docker/docker-compose.yml up --build` | Docker Compose | Build e subida de backend + frontend |

Banco criado antes do Alembic (sem tabela `alembic_version`): veja o procedimento de `alembic stamp` em [`docs/DATABASE.md`](docs/DATABASE.md). Faça backup do `.db` antes de migrar.

---

## 🎨 Identidade visual

Logos WebP em `assets/webp/` (originais PNG preservados em `assets/`):

| Arquivo | Uso |
|---|---|
| `logo-horizontal-dark-text-02.webp` | Horizontal, fundo claro |
| `logo-horizontal-white-text-01.webp` | Horizontal, fundo escuro |
| `icon-mark-clean-04.webp` | Marca + texto empilhados |
| `logo-stacked-black-bg-03.webp`, `icon-mark-glow-black-bg-05.webp`, `icon-mark-halo-black-bg-06.webp` | Com fundo preto/halo herdado da origem |

O painel exibe `frontend/public/logo.webp` no cabeçalho e `frontend/public/logo-dark.webp` no modo escuro; o favicon é `frontend/src/app/icon.png` (convenção do App Router). Diretrizes de interface em [`docs/DESIGN.md`](docs/DESIGN.md): base branca, verde só como acento funcional, mobile-first a partir de 320px, foco visível e reduced-motion.

<p align="center">
  <img src="assets/webp/icon-mark-clean-04.webp" alt="Freelance Hunter" width="180">
</p>

---

## 📏 Convenções

- **Zero invenção:** nenhuma fonte é cadastrada automaticamente; nenhum anúncio ou canal de contato gratuito é inventado.
- **TypeScript estrito sem `any`**; `frontend/src/lib/api.ts` é o único cliente HTTP.
- **Python tipado com testes pytest** para toda lógica nova.
- **Fonte só com permissão:** toda nova fonte deve demonstrar permissão para coleta (termos de uso, robots, política do provedor).
- **Sem segredos** no repositório; `.env` e banco local fora do Git; nada secreto em `NEXT_PUBLIC_*`.
- **Sem commit sem pedido** explícito.
- **Sem pasta `apps/`.**
- **Modelos de IA:** não usar Fable; apenas Opus e Haiku. Haiku para tarefas mecânicas, Opus para features, refatorações, revisão e documentação longa. A sessão principal orquestra, delega em paralelo e só verifica (`pytest`, `npm run typecheck`, `npm run build`, `curl`). Detalhes em [`CLAUDE.md`](CLAUDE.md).

---

## 🗺️ Roadmap

Fonte: [`docs/ROADMAP.md`](docs/ROADMAP.md).

- [x] 1. MVP local, código inicial entregue.
- [ ] 2. Validar feeds autorizados reais e construir adaptadores por fonte.
  - [x] Adaptador Reddit via API oficial.
- [ ] 3. Worker externo, recuperação de jobs e limites por fonte.
  - [x] Migrações Alembic (`0001`, `0002`).
- [ ] 4. Melhorar deduplicação, evidências e avaliação manual de contato.
  - [x] Scoring explicável (`score_reasons`).
- [ ] 5. Testes E2E, autenticação antes de deploy público e PostgreSQL opcional.

---

## 🆘 Ajuda

- **Onde olhar:** contrato HTTP em [`docs/API.md`](docs/API.md) ou Swagger em `http://127.0.0.1:8000/docs`; erros de coleta aparecem no histórico de execução (`GET /api/v1/collections`, campo `errors`).
- **Porta ocupada:** o painel usa 3100 e a API 8000; pare os servidores locais antes de subir o Docker.
- **Coleta já em andamento:** `POST /collections` devolve `409` até a execução atual terminar.
- **Reddit sem credenciais:** a coleta termina como `completed_with_errors` com a mensagem `Configure REDDIT_CLIENT_ID e REDDIT_CLIENT_SECRET em backend/.env`.
- **Reddit:** RSS e raspagem não são usados (o robots.txt do Reddit bloqueia); só a API oficial.
- **Restrições:** só HTTPS público na porta 443; `localhost`, `.local` e IPs privados/reservados são recusados. Não use Playwright para contornar CAPTCHA, paywall, login ou rate limits.
- **Limites conhecidos:**
  - Sem autenticação: não exponha a API fora do localhost.
  - A validação de URL resolve DNS antes do acesso, mas há risco residual de DNS rebinding/TOCTOU (SSRF); cadastre só fontes confiáveis.
  - A coleta roda dentro do processo da API; reiniciar a API pode interromper a execução.
  - O coletor HTML é genérico e pode não identificar todas as vagas.
  - A classificação é heurística e não verifica a legitimidade do anúncio.
  - O boot da API cria tabelas ausentes (`create_all`), mas não altera tabelas existentes: rode `alembic upgrade head` após atualizar o código.
  - Backup: copie `backend/data/freelance.db` com a aplicação parada.

---

## 📖 Documentação

| Documento | Conteúdo |
|---|---|
| [`docs/PRD.md`](docs/PRD.md) | Problema, usuário-alvo, requisitos RF-001 a RF-008, fora do MVP, critérios de aceite |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Decisão de arquitetura, responsabilidades por pasta, limitações deliberadas |
| [`docs/API.md`](docs/API.md) | Contrato HTTP `/api/v1` (inclui `/profile`, `/profile/cv`, `/profile/options` e a fonte `reddit`), `score_reasons`, códigos de erro |
| [`docs/DATABASE.md`](docs/DATABASE.md) | Tabelas, migrações Alembic, `alembic stamp` para bancos antigos |
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | ADR-001 a ADR-009 |
| [`docs/DESIGN.md`](docs/DESIGN.md) | Design system e telas |
| [`docs/ENVIRONMENT.md`](docs/ENVIRONMENT.md) | Variáveis de ambiente |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | Próximas etapas |
| [`docs/SECURITY.md`](docs/SECURITY.md) | Segurança e uso aceitável |
| [`AGENTS.md`](AGENTS.md) | Regras para agentes de código |
| [`CLAUDE.md`](CLAUDE.md) | Contexto de execução, modelos de IA e orquestração |
| [`CHANGELOG.md`](CHANGELOG.md) | Histórico de versões |
| [`assets/webp/README.md`](assets/webp/README.md) | Conversão PNG → WebP das logos |

---

<p align="center">
  Licença: a definir<br>
  <small>Última atualização: 11/novembro/2026</small>
</p>
