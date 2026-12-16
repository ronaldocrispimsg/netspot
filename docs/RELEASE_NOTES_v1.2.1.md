# NetSpot v1.2.1 — Bootstrap Automático do n8n via `.env` e Template Telegram Refinado

Release de manutenção **v1.2.1** do **NetSpot**, garantindo configuração automática e imediata do fluxo de notificações no n8n a partir do `.env`, prevenção de incompatibilidade com PostgreSQL 15 e aprimoramento visual das mensagens enviadas ao Telegram.

---

## Principais Melhorias

### 1. Bootstrap Automático do n8n (`N8N/entrypoint.sh` e `docker-compose.yml`)
- **Zero-Config no Primeiro Subir**: Ao executar `docker compose up -d`, o script `N8N/entrypoint.sh` cria/atualiza automaticamente no banco do n8n as credenciais do **RabbitMQ** e do **Telegram Bot** a partir das variáveis do `.env`.
- **Importação e Ativação Automática**: O workflow `N8N/workflows/netspot_notifications_workflow.json` (`id: netspot-notif-wf-01`) é importado automaticamente e já publicado/ativado caso `NETSPOT_TELEGRAM_BOT_TOKEN` e `NETSPOT_TELEGRAM_CHAT_ID` estejam preenchidos no `.env` (caso contrário, permanece importado como inativo sem gerar erros).
- **Prevenção de Incompatibilidade**: Imagem do serviço `n8n` fixada em `docker.n8n.io/n8nio/n8n:3.6.5` no `docker-compose.yml`, evitando que atualizações automáticas de `latest` quebrem a compatibilidade com o PostgreSQL 15.

### 2. Template de Notificação ao Telegram (`N8N/workflows/netspot_notifications_workflow.json`)
- Substituído o separador longo de 23 caracteres por `────────────────` (16 caracteres), eliminando quebras de linha indesejadas na tela de smartphones.
- Títulos e blocos padronizados (`NETSPOT • ...`) preservando a sanitização HTML (`esc()`).

---

## Validação
- Suíte completa no Pytest: **93/93 testes aprovados**.
- `netspot-n8n` validado subindo com `1 published workflow` e `netspot.notifications` ativo no RabbitMQ (`consumers = 1`).
