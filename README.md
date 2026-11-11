# Freelance Hunter — MVP local

Dashboard Next.js + backend Python/FastAPI para descobrir **anúncios públicos** de contratação freelancer por RSS e HTML autorizado. **Não** compra créditos, acessa contas privadas, envia candidaturas ou garante que o contato do anúncio seja gratuito.

## Estrutura (sem pasta `apps/`)

```
freelance-hunter/
├── frontend/    # Next.js / React / TypeScript / Tailwind / shadcn/ui
├── backend/     # FastAPI / SQLAlchemy / SQLite / coletores
├── docs/         # PRD, arquitetura, APIs, segurança e decisões
└── scripts/      # inicialização Windows PowerShell
```

## Pré-requisitos
- Python 3.11+ (recomendado 3.12)
- Node.js 20+ e npm
- Windows PowerShell ou dois terminais

## Instalação no Windows (VS Code)

1. Extraia o ZIP e abra a pasta `freelance-hunter` no VS Code.
2. Abra dois terminais PowerShell.
3. Terminal 1: `powershell -ExecutionPolicy Bypass -File .\scripts\start-backend.ps1`
4. Terminal 2: `powershell -ExecutionPolicy Bypass -File .\scripts\start-frontend.ps1`
5. Acesse `http://localhost:3100`. API: `http://127.0.0.1:8000/docs`.

Instalação manual (alternativa):

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e '.[dev]'
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Em outro terminal:

```powershell
cd frontend
copy .env.local.example .env.local
npm install
npm run dev
```

## Docker (alternativa)

```powershell
docker compose -f docker/docker-compose.yml up --build
```

Sobe backend em `http://127.0.0.1:8000` e frontend em `http://localhost:3100`. Banco SQLite fica no volume `data`. Pare os servidores locais antes, pois usam as mesmas portas.

## Primeiros passos

1. Abra **Fontes de coleta** > **Nova fonte**.
2. Insira o endereço HTTPS de um feed RSS/Atom público que permita consulta automatizada. Exemplo de formato: `https://dominio-autorizado.com/vagas.rss` (endereço ilustrativo, NÃO é uma fonte real).
3. Clique **Coletar agora**. O dashboard mostra URLs originais, pontuações, favoritos e possibilidade de registrar uma proposta.
4. Os filtros são locais no frontend e a exportação CSV vem da API.

**Nenhuma fonte é cadastrada automaticamente:** evita inventar anúncios e acessar sites sem verificar permissão. Antes de cadastrar qualquer URL, confira os termos de uso, robots e política do provedor. O coletor HTML é deliberadamente genérico e requer adaptação para sites específicos. Playwright é opcional, disponível em `backend/app/collectors/browser.py`, mas não conectado ao fluxo automático do MVP.

## Testes

```powershell
cd backend
python -m pytest -q
cd ..\frontend
npm run typecheck
npm run build
```

## Restrições intencionais do MVP
- Usuário único, **apenas localhost**. Não exponha a API na Internet: endpoints não têm autenticação.
- A coleta é iniciada manualmente. Não há agendamento confiável integrado ou worker externo neste MVP.
- SQLite criado em `backend/data/freelance.db`; backup copiando o arquivo com aplicação parada.
- Sem acesso a grupos privados, Facebook/LinkedIn autenticados ou bypass de bloqueios.
- A classificação é heurística, não IA. Contato sempre `unverified` até revisão humana.
- O sistema valida URLs antes do acesso, mas não garante isolamento SSRF contra DNS rebinding; use somente fontes confiáveis e aprovadas pelo operador.
- Esquema versionado com Alembic: rode `alembic upgrade head` em `backend/` após atualizar o código (detalhes em `docs/DATABASE.md`). O boot ainda cria tabelas ausentes para uso local.

## Próximos incrementos
Adaptadores específicos autorizados (API/RSS), histórico de execução mais detalhado, agendamento com processo worker, integração opcional PostgreSQL e testes end-to-end.

Consulte `docs/` para o contrato de produto, arquitetura e decisões.
