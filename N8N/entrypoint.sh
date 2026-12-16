#!/bin/sh
set -e

WF_SRC="/workflows/netspot_notifications_workflow.json"
WF_ID="netspot-notif-wf-01"

if [ -f "$WF_SRC" ]; then
  echo "[netspot-n8n-bootstrap] Preparando credenciais e workflow a partir do ambiente..."

  node -e '
    const fs = require("fs");

    const rmqHost = (process.env.RABBITMQ_HOST || "rabbitmq").trim();
    const rmqPort = Number(process.env.RABBITMQ_PORT || 5672);
    const rmqUser = (process.env.RABBITMQ_USER || "guest").trim();
    const rmqPass = process.env.RABBITMQ_PASSWORD || "guest";
    const tgToken = (process.env.NETSPOT_TELEGRAM_BOT_TOKEN || "").trim();
    const tgChatId = (process.env.NETSPOT_TELEGRAM_CHAT_ID || "").trim();

    const creds = [
      {
        id: "netspot-rmq-cred-01",
        name: "NetSpot RabbitMQ",
        type: "rabbitmq",
        data: {
          hostname: rmqHost,
          port: rmqPort,
          username: rmqUser,
          password: rmqPass,
          vhost: "/",
          ssl: false
        }
      }
    ];

    if (tgToken && !tgToken.includes("seu_telegram")) {
      creds.push({
        id: "netspot-tg-cred-01",
        name: "NetSpot Telegram Bot",
        type: "telegramApi",
        data: {
          accessToken: tgToken,
          baseUrl: "https://api.telegram.org"
        }
      });
    }

    fs.writeFileSync("/tmp/n8n_creds.json", JSON.stringify(creds));

    const wf = JSON.parse(fs.readFileSync("/workflows/netspot_notifications_workflow.json", "utf8"));
    wf.id = "netspot-notif-wf-01";
    const hasTelegramConfig = Boolean(tgToken && tgChatId && !tgToken.includes("seu_telegram") && !tgChatId.includes("seu_telegram"));
    wf.active = hasTelegramConfig;

    for (const node of wf.nodes || []) {
      if (node.name === "RabbitMQ Trigger") {
        node.credentials = {
          rabbitmq: { id: "netspot-rmq-cred-01", name: "NetSpot RabbitMQ" }
        };
      }
      if (node.name === "Telegram Node") {
        node.parameters = node.parameters || {};
        node.parameters.chatId = hasTelegramConfig ? tgChatId : "CHAT_ID_PLACEHOLDER";
        if (tgToken && !tgToken.includes("seu_telegram")) {
          node.credentials = {
            telegramApi: { id: "netspot-tg-cred-01", name: "NetSpot Telegram Bot" }
          };
        }
      }
    }

    fs.writeFileSync("/tmp/n8n_wf.json", JSON.stringify(wf));
    fs.writeFileSync("/tmp/n8n_should_publish", hasTelegramConfig ? "1" : "0");
  '

  n8n import:credentials --input=/tmp/n8n_creds.json >/dev/null 2>&1 || true
  n8n import:workflow --input=/tmp/n8n_wf.json >/dev/null 2>&1 || true

  if [ "$(cat /tmp/n8n_should_publish 2>/dev/null)" = "1" ]; then
    n8n publish:workflow --id="$WF_ID" >/dev/null 2>&1 || true
    echo "[netspot-n8n-bootstrap] Workflow $WF_ID importado e ativado com sucesso."
  else
    echo "[netspot-n8n-bootstrap] Workflow $WF_ID importado como inativo (defina NETSPOT_TELEGRAM_BOT_TOKEN e NETSPOT_TELEGRAM_CHAT_ID no .env para ativar)."
  fi

  rm -f /tmp/n8n_creds.json /tmp/n8n_wf.json /tmp/n8n_should_publish
fi

exec /docker-entrypoint.sh "$@"
