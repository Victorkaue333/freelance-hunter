# Contrato HTTP /api/v1

- `GET /health` — status da API
- `GET /stats` — totais
- `GET /sources` — lista fontes
- `POST /sources` — `{name,url,kind:'rss'|'html',enabled}`
- `PATCH /sources/{id}?enabled=true|false` — habilita/desabilita
- `GET /opportunities?q=&hiring_only=&favorites=&contact=&limit=` — lista filtrada
- `GET /opportunities/{id}` — detalhe
- Oportunidade inclui `score` (0–100) e `score_reasons`: motivos heurísticos separados por `; `, cada um com os pontos somados, ex.: `Tecnologias: python, react (+12); Anúncio de contratação (+20)`. Vazio em registros anteriores à migração `0002`.
- `PATCH /opportunities/{id}` — favorito, descartado, notas, revisão de contratação ou contato
- `POST /collections` — dispara coleta manual, retorna execução `202`
- `GET /collections` — histórico
- `GET /collections/{id}` — consulta execução
- `GET /applications` — lista propostas
- `POST /applications` — registra intenção de propor
- `GET /exports/opportunities.csv` — exporta CSV

OpenAPI navegável em http://127.0.0.1:8000/docs quando a API estiver rodando.

Erros: `404` inexistente, `409` conflito, `422` validação. A API local **não tem autenticação** e não deve ser exposta em rede pública.
