# Contrato HTTP /api/v1

- `GET /health` — status da API
- `GET /stats` — totais
- `GET /sources` — lista fontes
- `POST /sources` — `{name,url,kind:'rss'|'html'|'reddit',enabled}`. Para `reddit`, a URL é `https://www.reddit.com/r/<subreddit>/` ou `https://www.reddit.com/r/<subreddit>/new/`; a coleta usa a API oficial (OAuth app-only, posts novos, até 50 por execução) e exige `REDDIT_CLIENT_ID` e `REDDIT_CLIENT_SECRET` (ver `docs/ENVIRONMENT.md`). Sem credenciais, o erro aparece em `errors` da execução
- `PATCH /sources/{id}?enabled=true|false` — habilita/desabilita
- `GET /opportunities?q=&hiring_only=&favorites=&contact=&limit=` — lista filtrada
- `GET /opportunities/{id}` — detalhe
- Oportunidade inclui `score` (0–100) e `score_reasons`: motivos heurísticos separados por `; `, cada um com os pontos somados, ex.: `Tecnologias: python, react (+12); Anúncio de contratação (+20)`. Vazio em registros anteriores à migração `0002`. Com perfil salvo, entram também `Bate com seu perfil: python (+8)` (8 pontos por tecnologia do perfil citada, teto 24) e `País de interesse: BR (+10)`.
- Oportunidade inclui `country`: código ISO-2 detectado por palavras-chave no título/descrição (primeira correspondência, palavra inteira) ou `null`.
- `PATCH /opportunities/{id}` — favorito, descartado, notas, revisão de contratação ou contato
- `POST /collections` — dispara coleta manual, retorna execução `202`
- `GET /collections` — histórico
- `GET /collections/{id}` — consulta execução
- `GET /applications` — lista propostas
- `POST /applications` — registra intenção de propor
- `GET /exports/opportunities.csv` — exporta CSV
- `GET /profile` — perfil único `{technologies:[...],countries:[...],cv_chars,updated_at}` (`cv_chars` é o tamanho do texto do currículo salvo; o texto em si não é retornado); cria o perfil vazio se ainda não existir
- `PUT /profile` — `{technologies:[...],countries:[...]}`; tecnologias em minúsculas, sem vírgula, até 60 caracteres; países com 2 letras (ex.: `BR`). Lista de países vazia = qualquer país, sem pontos por país. Reavalia todas as oportunidades (atualiza `score`, `score_reasons`, `technologies` e `country`; favorito, descarte, notas e revisões manuais ficam intactos) e retorna o perfil com `rescored` (quantidade reavaliada)
- `POST /profile/cv` — multipart com campo `file` (`.pdf` ou `.docx`, até 5 MB). Extrai o texto, guarda em `profiles.cv_text` (substitui o anterior) e retorna `{detected:[...],chars}`: tecnologias de `KNOWN_TECH` encontradas e tamanho do texto. Não altera as tecnologias do perfil; a confirmação é feita na interface e salva via `PUT /profile`. `413` acima de 5 MB; `422` para outro tipo ou arquivo ilegível
- `GET /profile/options` — `{technologies:[...],countries:[...]}`: tecnologias conhecidas e países com palavras-chave (`backend/app/services/skills.py`)

OpenAPI navegável em http://127.0.0.1:8000/docs quando a API estiver rodando.

Erros: `404` inexistente, `409` conflito, `413` arquivo grande demais, `422` validação. A API local **não tem autenticação** e não deve ser exposta em rede pública.
