# PRD — Freelance Hunter

## Problema
Plataformas de contratação frequentemente restringem o primeiro contato por créditos ou assinatura. Precisamos identificar anúncios públicos recentes com intenção explícita de contratar freelancer, preservando link original e distinguindo contato gratuito de não verificado.

## Usuário-alvo
Desenvolvedor freelancer que procura projetos de sites institucionais, landing pages, APIs, React/Next.js, Python e correções de bugs.

## Escopo implementado
- RF-001: cadastrar, listar e ativar/desativar fonte RSS/HTML pública.
- RF-002: iniciar coleta manual, obter estado e histórico de coleta.
- RF-003: normalizar anúncio, salvar URL original e impedir URL duplicada.
- RF-004: classificação heurística de contratação, tecnologias, orçamento e trabalho remoto.
- RF-005: contato conservador (`unverified`) e revisão manual de contato.
- RF-006: listar e filtrar oportunidades, favoritar, descartar e anotar.
- RF-007: registrar intenção de proposta e exportar CSV.
- RF-008: métricas do dashboard.

## Fora do MVP
Envio automático de propostas, acesso a dados não públicos, busca irrestrita em Facebook/LinkedIn, notificações automáticas, IA paga, multiusuário e deploy público.

## Critérios de aceite
- Um anúncio `For Hire` não deve ser marcado como contratando.
- A ausência de evidência de contato gratuito produz `unverified`.
- Recoleta da mesma URL não cria duplicata.
- Falha em uma fonte gera registro de erro sem impedir as demais.
- Frontend recebe dados somente da API.
