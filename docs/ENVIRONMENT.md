# Variáveis de ambiente

`frontend/.env.local`: `NEXT_PUBLIC_API_URL` — URL pública local da API; não inclui segredo.

`backend` (lidas do ambiente; ao iniciar, a API também carrega `backend/.env` e depois o `.env` da raiz, sem sobrescrever variáveis já definidas — os dois arquivos são ignorados pelo Git; modelo em `.env.example` na raiz):
- `DATABASE_URL` — string SQLite ou PostgreSQL SQLAlchemy (opcional).
- `CORS_ORIGINS` — lista de origens de front permitidas; padrão `http://localhost:3100`.
- `REDDIT_CLIENT_ID` e `REDDIT_CLIENT_SECRET` — credenciais de um app do tipo *script* criado em https://www.reddit.com/prefs/apps, usadas só pelas fontes `reddit` (token app-only, sem login de usuário). Coloque em `backend/.env`; nunca no frontend nem no Git.
- `REDDIT_USER_AGENT` — User-Agent enviado à API do Reddit; padrão `windows:freelance-hunter:0.1 (uso pessoal local)`. O Reddit pede um valor descritivo e único.

Nunca copiar chaves secretas para variáveis `NEXT_PUBLIC_*`.
