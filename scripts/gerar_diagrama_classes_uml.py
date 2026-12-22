#!/usr/bin/env python3
"""
Gerador do Diagrama de Classes UML de Alta Resolução (300 DPI) para o TCC NetSpot.
Gera 'Escrita_TCC/Escrita_latex/assets/diagrama_classes.jpg' fiel ao código real v1.2.1:
- Backend/models.py (9 entidades incluindo HostGroup e HostGroupMember)
- Backend/metrics.py, circuit_breaker.py, mq_manager.py, monitor_engine.py, scheduler.py, snmp_engine.py
- Backend/schemas.py (contratos Pydantic reais)
"""

import math
import os
from PIL import Image, ImageChops, ImageDraw, ImageFont

WIDTH = 3300
HEIGHT = 2500

IMG_PATH = "Escrita_TCC/Escrita_latex/assets/diagrama_classes.jpg"
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

font_title = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 38)
font_sub = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 20)
font_pkg = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 23)
font_class_name = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 22)
font_stereotype = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf"), 17)
font_body_mono = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono.ttf"), 16)
font_card = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 17)
font_label = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-BoldOblique.ttf"), 15)
font_footer = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 16)

COLOR_BG = (255, 255, 255)
COLOR_TEXT = (15, 15, 15)
COLOR_HEADER_BG = (232, 232, 232)
COLOR_BORDER = (35, 35, 35)
COLOR_PKG_BG = (246, 246, 246)
COLOR_PKG_BORDER = (160, 160, 160)
COLOR_TAB_BG = (232, 232, 232)
COLOR_ACCENT = (45, 45, 45)
COLOR_LINE = (30, 30, 30)

img = Image.new("RGB", (WIDTH, HEIGHT), COLOR_BG)
draw = ImageDraw.Draw(img)


def draw_package(x1, y1, x2, y2, title):
    draw.rounded_rectangle([x1, y1, x2, y2], radius=10, fill=COLOR_PKG_BG, outline=COLOR_PKG_BORDER, width=2)
    tw = draw.textlength(title, font=font_pkg)
    tab_w = int(tw) + 36
    draw.rounded_rectangle([x1, y1 - 38, x1 + tab_w, y1 + 4], radius=6, fill=COLOR_TAB_BG, outline=COLOR_PKG_BORDER, width=2)
    draw.text((x1 + 18, y1 - 31), title, fill=COLOR_TEXT, font=font_pkg)


def draw_class(x, y, w, h, stereotype, class_name, attributes, methods, header_bg=COLOR_HEADER_BG):
    line_h = 22
    header_h = 56 if stereotype else 40
    needed_h = header_h + 10 + len(attributes) * line_h
    if methods:
        needed_h += 14 + len(methods) * line_h
    needed_h += 10
    assert needed_h <= h, f"Altura insuficiente em '{class_name}': precisa {needed_h}px, tem {h}px"

    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=(255, 255, 255), outline=COLOR_BORDER, width=2)
    draw.rounded_rectangle([x, y, x + w, y + header_h], radius=6, fill=header_bg, outline=COLOR_BORDER, width=2)
    # Quadrar cantos inferiores do header
    draw.rectangle([x + 1, y + header_h - 6, x + w - 1, y + header_h], fill=header_bg)
    draw.line([x, y + header_h, x + w, y + header_h], fill=COLOR_BORDER, width=2)

    cur_y = y + 6
    if stereotype:
        st_w = draw.textlength(stereotype, font=font_stereotype)
        assert st_w <= w - 16, f"Stereotype excedeu largura em '{class_name}'"
        draw.text((x + (w - st_w) / 2, cur_y), stereotype, fill=COLOR_ACCENT, font=font_stereotype)
        cur_y += 22

    name_w = draw.textlength(class_name, font=font_class_name)
    assert name_w <= w - 16, f"Nome excedeu largura em '{class_name}'"
    draw.text((x + (w - name_w) / 2, cur_y), class_name, fill=COLOR_TEXT, font=font_class_name)

    cur_y = y + header_h + 9
    for attr in attributes:
        aw = draw.textlength(attr, font=font_body_mono)
        assert aw <= w - 22, f"Atributo excedeu largura em '{class_name}': '{attr}' ({aw} > {w - 22})"
        draw.text((x + 12, cur_y), attr, fill=COLOR_TEXT, font=font_body_mono)
        cur_y += line_h

    if methods:
        sep_y = cur_y + 4 if attributes else y + header_h
        if attributes:
            draw.line([x, sep_y, x + w, sep_y], fill=COLOR_BORDER, width=2)
        cur_y = sep_y + 9
        for method in methods:
            mw = draw.textlength(method, font=font_body_mono)
            assert mw <= w - 22, f"Método excedeu largura em '{class_name}': '{method}' ({mw} > {w - 22})"
            draw.text((x + 12, cur_y), method, fill=COLOR_TEXT, font=font_body_mono)
            cur_y += line_h


def draw_dashed_segment(p1, p2, color, width=2, dash=10, gap=7):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0
    while pos < dist:
        end = min(pos + dash, dist)
        draw.line(
            [(p1[0] + ux * pos, p1[1] + uy * pos), (p1[0] + ux * end, p1[1] + uy * end)],
            fill=color, width=width
        )
        pos += dash + gap


def draw_arrowhead(p_from, p_to, color, size=12, open_head=False):
    dx, dy = p_to[0] - p_from[0], p_to[1] - p_from[1]
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux
    left = (p_to[0] - ux * size + px * (size * 0.55), p_to[1] - uy * size + py * (size * 0.55))
    right = (p_to[0] - ux * size - px * (size * 0.55), p_to[1] - uy * size - py * (size * 0.55))
    if open_head:
        draw.line([left, p_to], fill=color, width=2)
        draw.line([right, p_to], fill=color, width=2)
    else:
        draw.polygon([p_to, left, right], fill=color)


def draw_pill_label(cx, cy, text, fg=COLOR_TEXT, bg=(255, 255, 255), border=(140, 140, 140)):
    tw = draw.textlength(text, font=font_label)
    px, py = 7, 3
    draw.rounded_rectangle([cx - tw / 2 - px, cy - 9 - py, cx + tw / 2 + px, cy + 9 + py], radius=4, fill=bg, outline=border, width=1)
    draw.text((cx - tw / 2, cy - 8), text, fill=fg, font=font_label)


def draw_orth_arrow(points, dashed=False, color=COLOR_LINE, width=2, label="", label_pos=None, start_card=None, end_card=None):
    for i in range(len(points) - 1):
        if dashed:
            draw_dashed_segment(points[i], points[i + 1], color, width)
        else:
            draw.line([points[i], points[i + 1]], fill=color, width=width)
    draw_arrowhead(points[-2], points[-1], color, size=12, open_head=dashed)
    if start_card:
        txt, cx, cy = start_card
        draw.text((cx, cy), txt, fill=COLOR_TEXT, font=font_card)
    if end_card:
        txt, cx, cy = end_card
        draw.text((cx, cy), txt, fill=COLOR_TEXT, font=font_card)
    if label:
        cx, cy = label_pos if label_pos else (
            (points[0][0] + points[-1][0]) / 2,
            (points[0][1] + points[-1][1]) / 2
        )
        draw_pill_label(cx, cy, label, fg=color)


# =========================================================================
# PACOTE 1: ENTIDADES DE DOMÍNIO E PERSISTÊNCIA (Backend/models.py)
# =========================================================================
draw_package(80, 185, 1860, 1795, "Pacote 1: Entidades de Domínio e Persistência (SQLAlchemy ORM — 9 Entidades)")

# User
draw_class(
    110, 225, 470, 275,
    "<<Entity / Security>>", "User (users)",
    [
        "- id: int [PK]",
        "- username: str [Unique, Indexed]",
        "- password_hash: str (Bcrypt 72B)",
        "- attempts: int = 0",
        "- locked: bool = False",
        "- locked_until: datetime | None",
        "- must_change_password: bool = True"
    ],
    []
)

# DNSCache
draw_class(
    110, 535, 470, 255,
    "<<Entity / Cache>>", "DNSCache (dns_cache)",
    [
        "- id: int [PK]",
        "- hostname: str [Unique, Indexed]",
        "- ip_list: str (JSON)",
        "- ttl: int",
        "- resolved_time: datetime",
        "- expires_time: datetime"
    ],
    []
)

# Host (Aggregate Root - Central)
draw_class(
    635, 225, 1140, 590,
    "<<Aggregate Root / Entity>>", "Host (hosts)  •  50 colunas",
    [
        "- id: int [PK, Indexed]                 - status: str (UP|DOWN|DEGRADED|UNKNOWN)",
        "- name: str [Unique, Indexed]           - status_ping / status_tcp: str",
        "- address: str (IPv4 | IPv6 | FQDN)     - severity: str (HEALTHY..CRITICAL)",
        "- port: int | None                      - health_score: int (0..100)",
        "- tcp_ports: str | None (CSV)           - fail_streak / success_streak: int",
        "- http_url: str | None                  - latency_ping / latency_tcp: float",
        "- http_enabled: bool = True             - last_check: datetime",
        "- last_http_protocol: str (HTTP|HTTPS)  - last_resolved_ip / hostname_resolved",
        "- http_latency / https_latency: float   - dns_ttl / dns_ttl_remaining: int",
        "- web_tcp_port / *_latency: int|float   - last_ttl_alert / last_preventive_alert",
        "- tcp_http_port_ok / tcp_https_port_ok  - snmp_enabled: bool = False",
        "- active: bool [Idx active+status]      - snmp_community: str = 'netspot'",
        "- active_time / deleted_at: datetime    - cpu/ram/disk_usage, disk_remaining",
        "- baseline_pending: bool = True         - network_traffic / *_in/out_bps: float",
        "- sla_rolling_ping/tcp/http (SLI 50)    - last_net_in/out_octets, last_net_check",
        "- jitter_ms_ping/tcp/http: float        - last_snmp_check: datetime",
        "- slope / slope_http: float             - trend / trend_http: str"
    ],
    [
        "+ checks: list[CheckResult]  (1..*)",
        "+ group_memberships: list[HostGroupMember]  (0..*)",
        "Nota: Cálculos analíticos desacoplados em Backend/metrics.py (Clean Architecture)."
    ],
    header_bg=(220, 220, 220)
)

# Fileira intermediária: CheckResult | SNMPMetric | Incident
draw_class(
    110, 915, 530, 345,
    "<<Entity / Series>>", "CheckResult (checks)",
    [
        "- id: int [PK, Indexed]",
        "- host_id: int [FK -> hosts.id]",
        "- host_name: str",
        "- check_type: str (ping|tcp|http|dns)",
        "- success: bool",
        "- latency: float | None (ms)",
        "- error: str | None",
        "- status_code: int | None",
        "- tcp_port: int | None",
        "- timestamp: datetime [Indexed]"
    ],
    []
)

draw_class(
    680, 915, 530, 345,
    "<<Entity / Series>>", "SNMPMetric (snmp_metrics)",
    [
        "- id: int [PK]",
        "- host_id: int [Indexed]",
        "- cpu: float (%)",
        "- ram: float (%)",
        "- disk: float (%)",
        "- network_in_bps: float | None",
        "- network_out_bps: float | None",
        "- network_total_bps: float | None",
        "- timestamp: datetime [Indexed]",
        "Índice: ix_snmp_metrics_host_ts"
    ],
    []
)

draw_class(
    1250, 915, 540, 345,
    "<<Entity / Lifecycle>>", "Incident (incidents)",
    [
        "- id: int [PK, Indexed]",
        "- host_name: str [Indexed]",
        "- status: str (OPEN | CLOSED) [Indexed]",
        "- reason: str (Probable Cause)",
        "- started_time: datetime [Indexed]",
        "- ended_time: datetime | None",
        "- duration_seconds: int | None",
        "Índice: ix_incidents_status_started",
        "Nota: Base para SLI de disponibilidade."
    ],
    []
)

# Fileira inferior: HostGroup | HostGroupMember | Alert
draw_class(
    110, 1365, 530, 380,
    "<<Entity / Collection>>", "HostGroup (host_groups)",
    [
        "- id: int [PK, Indexed]",
        "- name: str(80) [NOT NULL]",
        "- name_normalized: str(80) [Indexed]",
        "- color: str(16) = '#1a73e8'",
        "- icon: str(32) = 'folder'",
        "- is_global: bool = True",
        "- created_by: int [FK -> users.id]",
        "- created_at: datetime",
        "- updated_at: datetime",
        "Índice: ix_host_groups_scope_name"
    ],
    [
        "+ members: list[HostGroupMember] (0..*)"
    ],
    header_bg=(228, 228, 228)
)

draw_class(
    680, 1365, 530, 380,
    "<<Associative N:N • host_group_members>>", "HostGroupMember",
    [
        "- group_id: int [PK, FK -> host_groups]",
        "- host_id: int [PK, FK -> hosts.id]",
        "- added_by: int [FK -> users.id]",
        "- added_at: datetime",
        "",
        "Chave Primária Composta:",
        "  (group_id, host_id)",
        "Cascade: ON DELETE CASCADE",
        "Índice: ix_host_group_members_host_group"
    ],
    [
        "Exclusão do grupo remove apenas vínculos."
    ],
    header_bg=(228, 228, 228)
)

draw_class(
    1250, 1365, 540, 380,
    "<<Entity / Audit>>", "Alert (alerts)",
    [
        "- id: int [PK]",
        "- host_id: int [Indexed]",
        "- alert_type: str",
        "- old_status: str",
        "- new_status: str",
        "- timestamp: datetime [Indexed]",
        "",
        "Índice: ix_alerts_host_ts"
    ],
    [
        "Rastreia transições e alertas preventivos."
    ]
)

# =========================================================================
# ASSOCIAÇÕES UML DO PACOTE 1 (CORREDORES DEDICADOS, ZERO SOBREPOSIÇÃO)
# =========================================================================
# Host -> CheckResult (1 -> 0..*)
draw_orth_arrow(
    [(760, 815), (760, 868), (375, 868), (375, 915)],
    start_card=("1", 768, 822), end_card=("0..*", 385, 885)
)

# Host -> SNMPMetric (1 -> 0..*)
draw_orth_arrow(
    [(945, 815), (945, 915)],
    start_card=("1", 954, 822), end_card=("0..*", 954, 885)
)

# Host -> Incident (1 -> 0..*) via host_name
draw_orth_arrow(
    [(1520, 815), (1520, 915)],
    start_card=("1", 1528, 822), end_card=("0..*", 1528, 885)
)

# Host -> Alert (1 -> 0..*) pelo corredor direito x=1822
draw_orth_arrow(
    [(1775, 620), (1822, 620), (1822, 1555), (1790, 1555)],
    start_card=("1", 1782, 592), end_card=("0..*", 1794, 1564)
)

# Host -> HostGroupMember (1 -> 0..*) pelo corredor vertical x=660
draw_orth_arrow(
    [(660, 815), (660, 1330), (705, 1330), (705, 1365)],
    start_card=("1", 668, 822), end_card=("0..*", 714, 1336)
)

# HostGroup -> HostGroupMember (1 -> 0..*) horizontal limpo
draw_orth_arrow(
    [(640, 1555), (680, 1555)],
    start_card=("1", 644, 1525), end_card=("0..*", 642, 1564)
)

# =========================================================================
# PACOTE 2: SERVIÇOS DE COLETA, ANÁLISE E RESILIÊNCIA
# =========================================================================
draw_package(1910, 185, 3220, 1795, "Pacote 2: Serviços de Coleta, Análise e Resiliência (Clean Architecture)")

# Fileira 1: MetricsService | HostCircuitBreaker
draw_class(
    1940, 225, 605, 375,
    "<<Service / Information Expert>>", "MetricsService (metrics.py)",
    [
        "+ MIN_SLA_SAMPLES: int = 5",
        "+ PING_WORSENING_TRENDS: tuple",
        "+ HTTP_WORSENING_TRENDS: tuple"
    ],
    [
        "+ compute_health(ping, tcp, http): tuple",
        "+ calc_sla_rolling_ping/tcp_ports/http()",
        "+ calculate_availability_from_incidents()",
        "+ calc_jitter_ping/tcp_ports/http()",
        "+ calc_latency_trend_ping/http()",
        "+ apply_preventive_logic(host): tuple"
    ],
    header_bg=(228, 228, 228)
)

draw_class(
    2585, 225, 605, 375,
    "<<Service / Pure Fabrication>>", "HostCircuitBreaker (circuit_breaker.py)",
    [
        "- state: CLOSED | OPEN | HALF_OPEN",
        "- failure_threshold: int = 5",
        "- recovery_timeout: float = 120.0s",
        "- failures: dict[int, int]",
        "- open_until: dict[int, float]"
    ],
    [
        "+ can_execute(host_id: int): bool",
        "+ record_success(host_id: int): void",
        "+ record_failure(host_id: int): void",
        "+ reset_host(host_id: int): void"
    ],
    header_bg=(228, 228, 228)
)

# Fileira 2: MonitorEngine | QueueManager
draw_class(
    1940, 715, 605, 420,
    "<<Orchestrator / Controller>>", "MonitorEngine / Scheduler",
    [
        "- _in_flight_hosts: set[int]",
        "- interval_seconds: int = 10s",
        "- max_concurrency: int = 20",
        "- allowed_community: str = 'netspot'"
    ],
    [
        "+ run_polling_cycle(): void",
        "+ process_host_check(host_id: int): void",
        "+ infer_probable_cause(db, host): str",
        "+ resolve_dns_cached(hostname): str",
        "+ open_or_close_incident(host): void"
    ],
    header_bg=(222, 222, 222)
)

draw_class(
    2585, 715, 605, 420,
    "<<Singleton / Indirection>>", "QueueManager (mq_manager.py)",
    [
        "- connection: RobustConnection",
        "- channel: RobustChannel",
        "- queues: netspot.host_checks,",
        "          netspot.notifications,",
        "          netspot.dlq (DLX: netspot.dlx)",
        "- prefetch_count: int = 32"
    ],
    [
        "+ connect(): void",
        "+ publish_host_checks(ids): void",
        "+ publish_notification(payload): void",
        "+ consume_host_checks(cb): void",
        "+ close(): void"
    ],
    header_bg=(222, 222, 222)
)

# Fileira 3: SNMPEngine | Retention & Notification Services
draw_class(
    1940, 1255, 605, 410,
    "<<Multivendor Engine>>", "SNMPEngine (snmp_engine.py)",
    [
        "- protocol: SNMPv2c (mpModel=1)",
        "- client: SNMPClient (UDP :161)",
        "- oid_cache: OIDCache",
        "- snmp_backoff: dict[int, float]"
    ],
    [
        "+ collect_snmp_metrics(host): dict",
        "+ snmp_get / snmp_walk(target, oid)",
        "+ compute_delta_octets(old, new, dt)",
        "+ get_snmp_backoff(host_id): float",
        "+ clear_snmp_backoff(host_id): void"
    ]
)

draw_class(
    2585, 1255, 605, 410,
    "<<Workers / Anti-Flapping>>", "Retention & Notification Services",
    [
        "- NETSPOT_RETENTION_DAYS: int = 0",
        "- flapping_window: float = 300.0s",
        "- flapping_max_changes: int = 4",
        "- antispam_window: float = 120.0s"
    ],
    [
        "+ purge_old_data(db): dict",
        "+ send_telegram_alert(msg): bool",
        "+ is_flapping_suppressed(msg, ts): bool",
        "+ _message_fingerprint(msg): str",
        "+ telegram_health_check(): dict"
    ]
)

# Dependências tracejadas limpas no Pacote 2 (corredores dedicados de 115px!)
# MonitorEngine -> MetricsService (<<uses>>)
draw_orth_arrow([(2242, 715), (2242, 600)], dashed=True, color=COLOR_ACCENT, label="<<uses>>", label_pos=(2242, 657))

# MonitorEngine -> HostCircuitBreaker (<<guards>>)
draw_orth_arrow([(2460, 715), (2460, 657), (2887, 657), (2887, 600)], dashed=True, color=COLOR_ACCENT, label="<<guards>>", label_pos=(2680, 657))

# MonitorEngine -> QueueManager (<<publishes>>) roteado no corredor livre abaixo das caixas
draw_orth_arrow(
    [(2520, 1135), (2520, 1162), (2625, 1162), (2625, 1135)],
    dashed=True, color=COLOR_ACCENT, label="<<publishes>>", label_pos=(2572, 1162)
)

# MonitorEngine -> SNMPEngine (<<collects>>)
draw_orth_arrow([(2242, 1135), (2242, 1255)], dashed=True, color=COLOR_ACCENT, label="<<collects>>", label_pos=(2242, 1195))

# MonitorEngine -> Notification Service (<<notifies>>)
draw_orth_arrow([(2475, 1135), (2475, 1210), (2887, 1210), (2887, 1255)], dashed=True, color=COLOR_ACCENT, label="<<notifies>>", label_pos=(2690, 1210))

# MonitorEngine -> Host (<<monitors>>) pelo corredor entre pacotes x=1885
draw_orth_arrow(
    [(1940, 750), (1885, 750), (1885, 420), (1775, 420)],
    dashed=True, color=COLOR_ACCENT, label="<<monitors>>", label_pos=(1885, 585)
)

# =========================================================================
# PACOTE 3: CONTRATOS DA API E DTOs (Backend/schemas.py)
# =========================================================================
draw_package(80, 1875, 3220, 2405, "Pacote 3: Contratos da API e Modelos de Validação (Pydantic DTOs — Backend/schemas.py)")

dto_specs = [
    (
        "<<DTO / Schema>>", "HostCreate / HostUpdate",
        [
            "+ name: str",
            "+ address: str (IP | FQDN)",
            "+ port: int | None",
            "+ ports: list[int] | None",
            "+ url / http_url: str | None",
            "+ http_enabled: bool",
            "+ snmp_enabled: bool",
            "+ snmp_community: str = 'netspot'"
        ],
        ["Validados em POST/PUT /host/*"]
    ),
    (
        "<<DTO / Schema>>", "HostGroupCreate / Update",
        [
            "+ name: str (1..80 chars)",
            "+ color: str | None = '#1a73e8'",
            "+ icon: str | None = 'folder'",
            "+ is_global: bool | None",
            "",
            "Escopo: NETSPOT_GROUPS_SCOPE",
            "  'global' | 'user'"
        ],
        ["Validados em /host-groups"]
    ),
    (
        "<<DTO / Schema>>", "GroupMembers / GroupsSync",
        [
            "HostGroupMembersRequest:",
            "  + host_ids: list[int]",
            "",
            "HostGroupsSyncRequest:",
            "  + group_ids: list[int]",
            "",
            "Operações N:N em lote / sync"
        ],
        ["/host-groups/{id}/members", "PUT /hosts/{id}/groups"]
    ),
    (
        "<<DTO / Schema>>", "NetworkDiscovery / Import",
        [
            "NetworkDiscoveryRequest:",
            "  + subnet: str (CIDR máx. /20)",
            "",
            "NetworkImportRequest:",
            "  + hosts: list[ImportHostItem]",
            "  + snmp_enabled: bool = True",
            "  + snmp_community: str = 'netspot'"
        ],
        ["POST /network/discover", "POST /network/import"]
    ),
    (
        "<<DTO / Schema>>", "Auth & BulkDeactivate",
        [
            "LoginRequest:",
            "  + username, password: str",
            "PasswordChangeRequest:",
            "  + current_password: str | None",
            "  + new_password: str",
            "BulkDeactivateRequest:",
            "  + host_ids / host_names: list"
        ],
        ["POST /auth/* & bulk-deactivate"]
    ),
]

box_w = 594
gap = 32
start_x = 110
for idx, (st, name, attrs, meths) in enumerate(dto_specs):
    bx = start_x + idx * (box_w + gap)
    draw_class(bx, 1920, box_w, 445, st, name, attrs, meths)

# Conversão monocromática pura + auto-crop com margem branca uniforme de 50px
img = img.convert("L").convert("RGB")
diff = ImageChops.difference(img, Image.new("RGB", img.size, COLOR_BG))
bbox = diff.getbbox()
if bbox:
    pad = 50
    cropped = img.crop(bbox)
    canvas = Image.new("RGB", (cropped.width + pad * 2, cropped.height + pad * 2), COLOR_BG)
    canvas.paste(cropped, (pad, pad))
    img = canvas

img.save(IMG_PATH, "JPEG", quality=95, subsampling=0, optimize=True, dpi=(300, 300))
print(f"OK: Diagrama de Classes UML gerado em '{IMG_PATH}' ({img.width}x{img.height} px, 300 DPI, P/B)")
