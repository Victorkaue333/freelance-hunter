# Contexto de execução

Este arquivo aplica as regras de `AGENTS.md` a assistentes e IDEs. Documento canônico: `docs/ARCHITECTURE.md` e `docs/PRD.md`. Prioridade: segurança das fontes, integridade de anúncios, interface legível e execução local no Windows.

## Modelos de IA e orquestração de agentes

Não usar Fable neste projeto. Usar apenas os modelos baratos: Opus e Haiku.

A sessão principal orquestra e delega. Regras:

- **Haiku**: tarefas mecânicas. Converter arquivos, localizar código, listar usos, edições pequenas em 1 ou 2 arquivos, rodar comandos e relatar saída.
- **Opus**: features completas, refatorações, revisão de código, decisões de arquitetura, documentação longa.
- Sempre informar o modelo ao criar o agente (`model: "haiku"` ou `model: "opus"`). Agente sem modelo herda o da sessão.
- Tarefas independentes saem em paralelo, numa única mensagem. Cada agente recebe arquivos, convenções e limites explícitos e devolve relatório: arquivos alterados, comandos rodados, pendências.
- A sessão principal não refaz trabalho delegado. Só verifica (`pytest`, `npm run typecheck`, `npm run build`, `curl`) e integra.

## Docker

Arquivos Docker ficam em `docker/`. Subir tudo: `docker compose -f docker/docker-compose.yml up --build`.
