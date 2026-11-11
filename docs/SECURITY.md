# Segurança e uso aceitável

1. Aplicação somente no localhost. Não publique a API sem autenticação, autorização e proteção das operações de coleta.
2. Somente URLs HTTPS públicas; bloquear redes privadas e loopback. Há validação DNS inicial, mas ainda existe risco residual de DNS rebinding/TOCTOU. Cadastre apenas fontes confiáveis e autorizadas.
3. Não usar Playwright para contornar CAPTCHA, paywall, autenticação, rate limits ou proteções de plataformas.
4. Não armazenar credenciais ou dados pessoais de terceiros. Salvar apenas dados que a fonte permite consultar e reter.
5. Respeitar termos, robots quando aplicável, limites e requisições de remoção.
6. Não enviar candidaturas ou mensagens em massa.
7. Arquivos `.env` e banco local não devem entrar no Git.
8. A classificação não representa verificação da legitimidade do anúncio.
9. Nunca executar scripts recebidos de conteúdo coletado; texto externo é dado não confiável.
10. Currículo (`POST /profile/cv`): aceita só `.pdf` ou `.docx` com assinatura de arquivo conferida, até 5 MB. A aplicação não guarda o arquivo (acima de 1 MB o servidor o mantém num arquivo temporário durante a requisição); apenas o texto extraído fica em `profiles.cv_text` no SQLite local, que não deve entrar no Git. As respostas da API trazem só as tecnologias detectadas e o tamanho do texto, e o texto não é registrado em log. O limite de 5 MB é conferido depois que o servidor recebe o upload, mais um motivo para manter a API apenas no localhost.
