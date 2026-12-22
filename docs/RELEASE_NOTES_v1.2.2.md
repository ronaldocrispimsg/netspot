# NetSpot v1.2.2 — Retenção Configurável, WCAG 2.1 AA, Padronização Visual e SLI

Release de manutenção **v1.2.2** do **NetSpot**, refinando a acessibilidade e o design system do frontend, corrigindo a terminologia técnica de SLA para SLI (disponibilidade / taxa de sucesso), parametrizando o teto de histórico por quantidade no `.env` e atualizando os scripts geradores de diagramas em 300 DPI (monocromáticos, padrão ABNT).

---

## Principais Melhorias

### 1. Limite de Histórico Configurável (`Backend/scheduler.py` e `.env.example`)
- Adicionada `get_max_check_history()` lendo `NETSPOT_MAX_CHECK_HISTORY` (padrão `30000` registros por host e protocolo; `<= 0` desativa o corte por quantidade em `cleanup_old_data()`).
- Documentada `NETSPOT_MAX_CHECK_HISTORY=0` em `.env.example`.
- Adicionados 3 novos testes unitários em `Backend/tests/test_retention.py`.

### 2. Terminologia Técnica Correta (SLA → SLI / Disponibilidade)
- Atualizados rótulos visíveis ao usuário em `Frontend/dashboard.html`, `Frontend/js/app.js`, `Backend/routes/hosts.py` e `Backend/metrics.py` para **Disponibilidade / Taxa de sucesso (SLI)**, mantendo identificadores internos (`sla_rolling_*`) para compatibilidade retroativa.

### 3. Acessibilidade WCAG 2.1 AA e Design System Padronizado
- Redesign dos toasts e cartões de alerta com `role`/`aria-live`, ícones SVG + badges de severidade, pausa de auto-fechamento no hover/foco e correção de contraste (mínimo `5.49:1` em texto/badges) em `Frontend/dashboard.html`, `Frontend/js/app.js`, `Frontend/js/login.js` e `Frontend/css/style.css`.
- Tokens semânticos globais (`--radius-*`, `--shadow-*`, `--sem-*`) em temas claro e escuro, alinhando cards, modais, tabelas e indicadores.

### 4. Geradores de Diagramas Técnicos (`scripts/gerar_*.py`)
- Atualizados e unificados em estilo monocromático P/B (300 DPI, sem títulos/rodapés, sem barras laterais, auto-crop `50px`):
  - `scripts/gerar_diagrama_arquitetura_eda.py`
  - `scripts/gerar_diagrama_classes_uml.py`
  - `scripts/gerar_diagrama_kathara.py`
  - `scripts/gerar_fluxograma_decisoes.py`
  - `scripts/gerar_header_protocolo.py` (novo gerador compacto e autoexplicativo)

---

## Validação
- Suíte completa no Pytest (`netspot-backend:test`): **96/96 testes aprovados (100%)**.
- Diagramas validados pixel a pixel em Python (`MONO=True`) e inspecionados visualmente.
