#!/usr/bin/env python3
"""
Gerador da Figura 4 — Arquitetura Orientada a Eventos do NetSpot (300 DPI).
Salva em 'Escrita_TCC/Escrita_latex/assets/image3.png'.
"""

import math
import os
from PIL import Image, ImageChops, ImageDraw, ImageFont

WIDTH = 3200
HEIGHT = 2080

OUT_PATH = "Escrita_TCC/Escrita_latex/assets/image3.png"
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

font_title = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 38)
font_subtitle = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 21)
font_cluster = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 21)
font_box_title = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 22)
font_box_sub = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 17)
font_label = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 16)
font_small = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 16)

BG = (255, 255, 255)
TEXT = (15, 15, 15)
TEXT_SUB = (70, 70, 70)
ACCENT = (35, 35, 35)
ACCENT_SEC = (70, 70, 70)
BORDER = (35, 35, 35)
CLUSTER_BG = (246, 246, 246)
CLUSTER_BORDER = (160, 160, 160)
TAB_BG = (232, 232, 232)
ALT_BG = (242, 242, 242)
LINE = (30, 30, 30)
LINE_DASH = (70, 70, 70)

img = Image.new("RGB", (WIDTH, HEIGHT), BG)
draw = ImageDraw.Draw(img)


def draw_cluster(x1, y1, x2, y2, title):
    draw.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=CLUSTER_BG, outline=CLUSTER_BORDER, width=2)
    # Título em aba clara com contorno fino (mesmo estilo do header_protocolo)
    tw = draw.textlength(title, font=font_cluster)
    tab_w = int(tw) + 32
    draw.rounded_rectangle([x1, y1 - 36, x1 + tab_w, y1 + 4], radius=6, fill=TAB_BG, outline=CLUSTER_BORDER, width=2)
    draw.text((x1 + 16, y1 - 28), title, fill=TEXT, font=font_cluster)


def draw_box(x, y, w, h, title, lines, fill=(255, 255, 255), title_color=TEXT, text_color=TEXT_SUB, border=BORDER, border_w=2, accent_bar=None):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=fill, outline=border, width=border_w)
    # Verifica largura do conteúdo
    line_h = 26
    total_h = 34 + len(lines) * line_h
    cur_y = y + max(14, (h - total_h) // 2)
    tw = draw.textlength(title, font=font_box_title)
    assert tw <= w - 32, f"Título excedeu largura da caixa '{title}': {tw} > {w - 32}"
    draw.text((x + (w - tw) / 2, cur_y), title, fill=title_color, font=font_box_title)
    cur_y += 34
    for ln in lines:
        lw = draw.textlength(ln, font=font_box_sub)
        assert lw <= w - 28, f"Linha excedeu largura da caixa '{title}': '{ln}' ({lw} > {w - 28})"
        draw.text((x + (w - lw) / 2, cur_y), ln, fill=text_color, font=font_box_sub)
        cur_y += line_h


def draw_dashed_segment(p1, p2, color, width=3, dash=12, gap=8):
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


def draw_arrowhead(p_from, p_to, color, size=14):
    dx, dy = p_to[0] - p_from[0], p_to[1] - p_from[1]
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux
    tip = p_to
    left = (tip[0] - ux * size + px * (size * 0.55), tip[1] - uy * size + py * (size * 0.55))
    right = (tip[0] - ux * size - px * (size * 0.55), tip[1] - uy * size - py * (size * 0.55))
    draw.polygon([tip, left, right], fill=color)


def draw_pill_label(cx, cy, text, color=TEXT, bg=(255, 255, 255), border=(140, 140, 140)):
    tw = draw.textlength(text, font=font_label)
    pad_x, pad_y = 10, 5
    x1, y1 = cx - tw / 2 - pad_x, cy - 10 - pad_y
    x2, y2 = cx + tw / 2 + pad_x, cy + 12 + pad_y
    draw.rounded_rectangle([x1, y1, x2, y2], radius=6, fill=bg, outline=border, width=1)
    draw.text((cx - tw / 2, cy - 9), text, fill=color, font=font_label)


def draw_arrow(points, dashed=False, color=LINE, width=3, bidirectional=False, label="", label_pos=None):
    for i in range(len(points) - 1):
        if dashed:
            draw_dashed_segment(points[i], points[i + 1], color, width)
        else:
            draw.line([points[i], points[i + 1]], fill=color, width=width)
    draw_arrowhead(points[-2], points[-1], color)
    if bidirectional:
        draw_arrowhead(points[1], points[0], color)
    if label:
        if label_pos is None:
            mid = len(points) // 2
            cx = (points[mid - 1][0] + points[mid][0]) / 2
            cy = (points[mid - 1][1] + points[mid][1]) / 2
        else:
            cx, cy = label_pos
        draw_pill_label(cx, cy, label, color=TEXT)


# =========================================================================
# COLUNA 1 (ESQUERDA): APRESENTAÇÃO
# =========================================================================
draw_cluster(80, 195, 1340, 585, "Camada de Apresentação (Frontend SPA)")

draw_box(
    130, 230, 1160, 140,
    "Navegador Web / Dashboard SPA",
    [
        "HTML5, CSS Design System WCAG 2.1 AA (Claro/Escuro), JS Vanilla",
        "100% Offline-First (Fontes WOFF2 + Chart.js local) • Cards 3D, Tabela NOC, Grupos N:N & Paginação"
    ],
    fill=(255, 255, 255), accent_bar=ACCENT
)

draw_box(
    220, 445, 980, 112,
    "Nginx Alpine Container  (netspot-frontend :8080)",
    [
        "Reverse Proxy /api/ → backend:8000 (timeout 130s) • Headers de Segurança & Gzip"
    ],
    fill=ALT_BG, accent_bar=ACCENT_SEC
)

# =========================================================================
# COLUNA 1 (ESQUERDA): PROCESSAMENTO & NÚCLEO
# =========================================================================
draw_cluster(80, 725, 1340, 1390, "Processamento & Núcleo (FastAPI)")

draw_box(
    130, 765, 1160, 230,
    "Backend FastAPI Container  (netspot-backend :8000)",
    [
        "Python 3.11/3.12 (Asyncio) • MonitorEngine & Scheduler (ciclo 10s)",
        "HostCircuitBreaker (5 falhas / backoff 120s) • Anti-Flapping & Anti-Spam",
        "Métricas Analíticas: Health Score, SLI (Taxa de Sucesso/Disponibilidade), Jitter & OLS",
        "Segurança: JWT, Bcrypt (72B), RBAC, Healthcheck (/healthz) & RetentionService"
    ],
    fill=TAB_BG, border_w=3, accent_bar=ACCENT
)

draw_box(
    130, 1110, 560, 235,
    "Checadores Multi-Protocolo",
    [
        "(Backend/checker.py)",
        "• ICMP Ping (sub-ms RTT)",
        "• Portas TCP concorrentes",
        "• HTTP/HTTPS & Resolução DNS",
        "• Descoberta LAN (Nmap CIDR /20)"
    ],
    fill=(255, 255, 255), accent_bar=ACCENT_SEC
)

draw_box(
    730, 1110, 560, 235,
    "Motor SNMPv2c Multivendor",
    [
        "(Backend/snmp_engine.py)",
        "• SNMPv2c (mpModel=1, UDP :161)",
        "• Linux (UCD-SNMP-MIB)",
        "• Windows (HOST-RESOURCES-MIB)",
        "• Cisco / MikroTik (64-bit Bps)"
    ],
    fill=(255, 255, 255), accent_bar=ACCENT
)

# =========================================================================
# COLUNA 2 (CENTRO): PERSISTÊNCIA + RESUMO DE GARANTIAS
# =========================================================================
draw_cluster(1460, 725, 2190, 1165, "Camada de Persistência")

draw_box(
    1505, 765, 640, 355,
    "PostgreSQL 15  (netspot-db :5432)",
    [
        "SQLAlchemy 2.0 + AsyncPG",
        "Pool Auto-Regenerativo (35 + 30)",
        "──────────────────────────",
        "9 Tabelas Relacionais:",
        "hosts, checks, snmp_metrics,",
        "incidents, alerts, dns_cache, users,",
        "host_groups, host_group_members",
        "Row Level Security (RLS) & Índices"
    ],
    fill=(255, 255, 255), border_w=3, accent_bar=ACCENT
)

draw_cluster(1460, 1265, 2190, 1520, "Garantias & Qualidade")
draw_box(
    1505, 1300, 640, 185,
    "Operação & Evidências (v1.2.1)",
    [
        "• 93/93 testes automatizados (Pytest)",
        "• WCAG 2.1 AA (claro/escuro, offline-first)",
        "• Escopo de grupos: NETSPOT_GROUPS_SCOPE",
        "• .env.example pronto p/ docker compose up"
    ],
    fill=(246, 246, 246), border=CLUSTER_BORDER, border_w=2
)

# =========================================================================
# COLUNA 3 (DIREITA): MENSAGERIA & AUTOMAÇÃO (EDA)
# =========================================================================
draw_cluster(2310, 725, 3120, 1985, "Camada de Mensageria & Automação (EDA)")

draw_box(
    2360, 765, 710, 255,
    "RabbitMQ 3  (netspot-rabbitmq :5672 / :15672)",
    [
        "Protocolo AMQP • Conexão Auto-Regenerativa",
        "• Fila: netspot.host_checks (checks assíncronos)",
        "• Fila: netspot.notifications (eventos/alertas)",
        "• Dead Letter Queue: netspot.dlq (DLX: netspot.dlx)",
        "• Healthcheck: rabbitmq-diagnostics -q ping"
    ],
    fill=(255, 255, 255), border_w=3, accent_bar=ACCENT
)

draw_box(
    2360, 1175, 710, 255,
    "n8n Automation Engine  (netspot-n8n:3.6.5 :5678)",
    [
        "Imagem fixada (3.6.5) p/ compatibilidade Postgres 15",
        "• Bootstrap via .env (N8N/entrypoint.sh)",
        "• RabbitMQ Trigger (netspot.notifications)",
        "• Formatação HTML sanitizada (esc) + Anti-Flapping",
        "• Healthcheck nativo: GET /healthz"
    ],
    fill=ALT_BG, border_w=2, accent_bar=ACCENT_SEC
)

draw_box(
    2430, 1625, 570, 195,
    "API do Telegram (Bot)",
    [
        "Alertas Preventivos, Incidentes,",
        "Recuperação, DNS & Saúde Crítica",
        "(Template compacto mobile-friendly)"
    ],
    fill=TAB_BG, title_color=TEXT, text_color=TEXT_SUB, border=BORDER, border_w=3
)

# Nota no rodapé da coluna EDA
draw.text((2365, 1885), "Observação: O bootstrap N8N/entrypoint.sh provisiona credenciais", fill=TEXT_SUB, font=font_small)
draw.text((2365, 1910), "e ativa o fluxo netspot-notif-wf-01 automaticamente quando token", fill=TEXT_SUB, font=font_small)
draw.text((2365, 1935), "e chatId do Telegram estão definidos no arquivo .env.", fill=TEXT_SUB, font=font_small)

# =========================================================================
# RODAPÉ (ESQUERDA + CENTRO): DISPOSITIVOS & ATIVOS MONITORADOS
# =========================================================================
draw_cluster(80, 1615, 2190, 1985, "Dispositivos (LAN / Kathará)")

draw_box(
    130, 1690, 640, 230,
    "Servidores Linux",
    [
        "ICMP Ping • TCP • HTTP/HTTPS • DNS",
        "SNMPv2c (CPU, RAM, Disco, Rede)",
        "Zonas BIND9 diretas e reversas (PTR)"
    ],
    fill=(255, 255, 255), accent_bar=ACCENT_SEC
)

draw_box(
    815, 1690, 640, 230,
    "Estações Windows",
    [
        "ICMP Ping • Portas TCP",
        "SNMPv2c (HOST-RESOURCES-MIB)",
        "CPU, RAM, Volumes C:\\ e Interfaces"
    ],
    fill=(255, 255, 255), accent_bar=ACCENT
)

draw_box(
    1500, 1690, 640, 230,
    "Roteadores & Switches",
    [
        "ICMP Ping • Disponibilidade L3",
        "SNMPv2c (Interfaces 32/64-bit Bps)",
        "router_core & router_lab1..3"
    ],
    fill=(255, 255, 255), accent_bar=ACCENT_SEC
)

# =========================================================================
# CONEXÕES ORTOGONAIS LIMPAS (ZERO SOBREPOSIÇÃO DE TEXTO OU ABAS)
# =========================================================================

# 1. Navegador -> Nginx
draw_arrow([(710, 370), (710, 445)], label="HTTP / Assets Estáticos", label_pos=(710, 408))

# 2. Nginx -> Backend FastAPI
draw_arrow([(710, 557), (710, 765)], label="REST API Proxy (:8000)", label_pos=(710, 645))

# 3. Backend -> Checadores & Motor SNMPv2c
draw_arrow([(410, 995), (410, 1110)], label="Coleta Assíncrona", label_pos=(410, 1052))
draw_arrow([(1010, 995), (1010, 1110)], label="Coleta SNMPv2c", label_pos=(1010, 1052))

# 4. Backend -> PostgreSQL (linha reta horizontal)
draw_arrow([(1290, 885), (1505, 885)], bidirectional=True, label="AsyncPG / ORM", label_pos=(1398, 845))

# 5. Backend <-> RabbitMQ (sobe para o corredor superior livre y=635, desce em x=2920 fora da aba)
draw_arrow(
    [(1180, 765), (1180, 635), (2920, 635), (2920, 765)],
    bidirectional=True, color=LINE, width=3,
    label="AMQP Pub/Sub  (host_checks & notifications)",
    label_pos=(2050, 635)
)

# 6. RabbitMQ -> n8n -> Telegram
draw_arrow([(2715, 1020), (2715, 1175)], label="AMQP Consumer (RabbitMQ Trigger)", label_pos=(2715, 1098))
draw_arrow([(2715, 1430), (2715, 1625)], label="HTTPS POST (Bot API)", label_pos=(2715, 1528))

# 7. Checadores -> Dispositivos (ICMP/TCP/HTTP/DNS) — desce por x=510 para ficar à direita da aba
draw_arrow([(510, 1345), (510, 1690)], color=LINE, width=3, label="ICMP / TCP / HTTP / DNS", label_pos=(510, 1500))

# 8. Motor SNMPv2c -> Dispositivos (UDP :161 — distribui para as 3 caixas em y=1560)
draw.line([(1010, 1345), (1010, 1560)], fill=LINE_DASH, width=3)
draw.line([(650, 1560), (1820, 1560)], fill=LINE_DASH, width=3)
draw_arrow([(650, 1560), (650, 1690)], color=LINE_DASH, width=3)
draw_arrow([(1135, 1560), (1135, 1690)], color=LINE_DASH, width=3)
draw_arrow([(1820, 1560), (1820, 1690)], color=LINE_DASH, width=3)
draw_pill_label(1010, 1500, "UDP :161 (SNMPv2c)", color=TEXT)

# Conversão monocromática pura + auto-crop com margem branca uniforme de 50px
img = img.convert("L").convert("RGB")
diff = ImageChops.difference(img, Image.new("RGB", img.size, BG))
bbox = diff.getbbox()
if bbox:
    pad = 50
    cropped = img.crop(bbox)
    canvas = Image.new("RGB", (cropped.width + pad * 2, cropped.height + pad * 2), BG)
    canvas.paste(cropped, (pad, pad))
    img = canvas

img.save(OUT_PATH, "PNG", optimize=True, dpi=(300, 300))
print(f"OK: Figura 4 salva em '{OUT_PATH}' ({img.width}x{img.height} px, 300 DPI, P/B)")
