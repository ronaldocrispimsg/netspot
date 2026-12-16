# NetSpot v1.2.0 — Filtros Personalizados (Grupos N:N), Paginação Server-Side e Polimento Global de UI

Lançamento da versão **v1.2.0** do **NetSpot**, adicionando organização escalável de dispositivos por grupos personalizados no backend e no frontend, paginação server-side, refinamento visual completo da interface e configuração imediata via `.env.example`.

---

## Principais Novidades

### 1. Filtros Personalizados (Grupos de Hosts N:N) e Paginação Server-Side
- **Persistência em Banco (`Backend/models.py`, `Backend/routes/groups.py`)**: Novas tabelas `host_groups` e `host_group_members` (relacionamento N:N com índices compostos) e índice `ix_hosts_active_status` em `hosts`.
- **Escopo Configurável**: Variável `NETSPOT_GROUPS_SCOPE` (`global` para equipe ou `user` para isolamento por usuário).
- **CRUD e Associação em Massa**: Endpoints `/host-groups`, `/host-groups/{id}/members` e `PUT /hosts/{id}/groups`, além de associação individual ou em lote por checkbox na barra de ações em massa.
- **Filtros Combináveis e Contadores Agregados**: Combinação simultânea de **grupo personalizado + status (`Todos`, `Online`, `Degradado`, `Offline`) + busca por nome/IP**, com contadores agregados sem consultas N+1.
- **Paginação Server-Side (`GET /hosts/paged`)**: Paginação no servidor com contagem por status dentro do recorte ativo, preservando retrocompatibilidade total em `GET /hosts/list`.

### 2. Interface SPA, Usabilidade e Identidade Visual
- **Cartão Compacto de Ações**: `Cadastrar host` e `Descoberta de rede (LAN)` em cartão 50%/50% abrindo os modais `#createHostModal` e `#networkDiscoveryModal`.
- **Barra de Filtros e Cartão do Host Refinados**: Botão `Lixeira` alinhado à direita na linha dos filtros de status (mantendo o modal unificado com envio em lote e restauração), correção de quebra de linha no cabeçalho/IP e nos mini-cards do host.
- **Polimento Global e Favicon Oficial**: Alturas uniformes de botões, inputs, chips e modais nos temas claro e escuro, ícones de lixeira outline padronizados e favicon oficial gerado a partir do símbolo da marca NetSpot (`Frontend/favicon.ico` e `Frontend/images/logo/favicon.png`).

### 3. Reprodutibilidade e Higiene do Repositório
- **`.env.example` Pronto para Uso**: Valores genéricos funcionais para subir os 5 serviços imediatamente com `cp .env.example .env && docker compose up -d`.
- **`.gitignore` Aprimorado**: Cobertura ampliada para artefatos de teste/cobertura, temporários, certificados locais e overrides do Docker Compose.

### 4. Qualidade e Testes
- **93 Testes Automatizados no Pytest (100% aprovados)**: 86 testes existentes + 7 novos testes em `Backend/tests/test_host_groups.py`.

---

## Como Executar a Versão v1.2.0

```bash
git clone https://github.com/ronaldocrispimsg/netspot.git
cd netspot
cp .env.example .env
docker compose up -d --build
```
