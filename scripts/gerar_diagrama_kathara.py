#!/usr/bin/env python3
"""
Gerador da Figura — Topologia do Laboratório Kathará do NetSpot (300 DPI).
Salva em 'Escrita_TCC/Escrita_latex/assets/laboratorio_kathara.png'.
"""

import math
import os
from PIL import Image, ImageChops, ImageDraw, ImageFont

WIDTH = 3200
HEIGHT = 2100
OUT_PATH = "Escrita_TCC/Escrita_latex/assets/laboratorio_kathara.png"
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

font_title = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 38)
font_sub = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 20)
font_cluster = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 20)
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


def draw_box(x, y, w, h, title, lines, fill=(255, 255, 255), title_color=TEXT, text_color=TEXT_SUB, border=BORDER, border_w=2, accent_bar=None):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=fill, outline=border, width=border_w)
    line_h = 26
    total_h = 34 + len(lines) * line_h
    cur_y = y + max(14, (h - total_h) // 2)
    tw = draw.textlength(title, font=font_box_title)
    assert tw <= w - 32, f"Título excedeu largura '{title}': {tw} > {w - 32}"
    draw.text((x + (w - tw) / 2, cur_y), title, fill=title_color, font=font_box_title)
    cur_y += 34
    for ln in lines:
        lw = draw.textlength(ln, font=font_box_sub)
        assert lw <= w - 28, f"Linha excedeu largura '{title}': '{ln}' ({lw} > {w - 28})"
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
        draw.line([(p1[0] + ux * pos, p1[1] + uy * pos), (p1[0] + ux * end, p1[1] + uy * end)], fill=color, width=width)
        pos += dash + gap


def draw_arrowhead(p_from, p_to, color, size=14):
    dx, dy = p_to[0] - p_from[0], p_to[1] - p_from[1]
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux
    left = (p_to[0] - ux * size + px * (size * 0.55), p_to[1] - uy * size + py * (size * 0.55))
    right = (p_to[0] - ux * size - px * (size * 0.55), p_to[1] - uy * size - py * (size * 0.55))
    draw.polygon([p_to, left, right], fill=color)


def draw_pill(cx, cy, text, color=TEXT, bg=(255, 255, 255), border=(140, 140, 140)):
    tw = draw.textlength(text, font=font_label)
    px, py = 10, 5
    draw.rounded_rectangle([cx - tw / 2 - px, cy - 10 - py, cx + tw / 2 + px, cy + 12 + py], radius=6, fill=bg, outline=border, width=1)
    draw.text((cx - tw / 2, cy - 9), text, fill=color, font=font_label)


def draw_arrow(points, dashed=False, color=LINE, width=3, label="", label_pos=None):
    for i in range(len(points) - 1):
        if dashed:
            draw_dashed_segment(points[i], points[i + 1], color, width)
        else:
            draw.line([points[i], points[i + 1]], fill=color, width=width)
    draw_arrowhead(points[-2], points[-1], color)
    if label:
        cx, cy = label_pos if label_pos else (points[0][0], (points[0][1] + points[-1][1]) / 2)
        draw_pill(cx, cy, label, color=color if color != LINE else TEXT)


# Área principal da topologia (deixa corredor direito x=2670..3120 para seta tracejada de monitoramento)
draw.rounded_rectangle([80, 175, 2650, 1665], radius=12, fill=CLUSTER_BG, outline=CLUSTER_BORDER, width=2)
tab_title = "Topologia Roteada em Containers Kathará (lab.conf)"
tab_w = int(draw.textlength(tab_title, font=font_cluster)) + 32
draw.rounded_rectangle([80, 140, 80 + tab_w, 179], radius=6, fill=TAB_BG, outline=CLUSTER_BORDER, width=2)
draw.text((96, 148), tab_title, fill=TEXT, font=font_cluster)

# 1. NetSpot Server (NOC)
draw_box(
    865, 225, 1000, 165,
    "NetSpot Server (NOC)",
    [
        "Bridge Docker (172.17.0.x) • containers netspot-backend e netspot-n8n",
        "FastAPI • PostgreSQL 15 • RabbitMQ 3 • n8n:3.6.5 • Nginx Alpine"
    ],
    fill=TAB_BG, title_color=TEXT, text_color=TEXT_SUB, border=BORDER, border_w=3
)

# 2. Router Core
draw_box(
    915, 520, 900, 145,
    "router_core  (172.17.0.2)",
    [
        "Roteador Core Kathará (Quagga / NAT MASQUERADE)",
        "Agente SNMPv2c ativo no boot (community: 'netspot')"
    ],
    fill=ALT_BG, border_w=3, accent_bar=ACCENT
)

draw_arrow(
    [(1365, 390), (1365, 520)],
    label="Rotas estáticas: 10.0.0.0/16 & 100.0.0.0/16 via 172.17.0.2",
    label_pos=(1365, 455)
)

# 3. Três colunas (Lab 1 | Lab 2 | Servidores)
cols = [
    {
        "cx": 485,
        "link": "100.0.1.0/24",
        "router_title": "router_lab1  (10.0.1.1/24)",
        "router_lines": ["Roteador de Distribuição • Quagga", "SNMPv2c ativo (community: 'netspot')"],
        "switch_title": "switch_lab1  (Switch L2)",
        "switch_lines": ["Comutação L2 • Spanning Tree (STP)"],
        "net_title": "Sub-rede Laboratório 1 (10.0.1.0/24)",
        "net_lines": [
            "15 Estações de Trabalho",
            "pc1 a pc15  (10.0.1.2 – 10.0.1.16)",
            "ICMP Ping + Agente SNMPv2c",
            "Community somente-leitura: 'netspot'"
        ],
        "accent": ACCENT_SEC,
    },
    {
        "cx": 1365,
        "link": "100.0.2.0/24",
        "router_title": "router_lab2  (10.0.2.1/24)",
        "router_lines": ["Roteador de Distribuição • Quagga", "SNMPv2c ativo (community: 'netspot')"],
        "switch_title": "switch_lab2  (Switch L2)",
        "switch_lines": ["Comutação L2 • Spanning Tree (STP)"],
        "net_title": "Sub-rede Laboratório 2 (10.0.2.0/24)",
        "net_lines": [
            "15 Estações de Trabalho",
            "pc16 a pc30  (10.0.2.2 – 10.0.2.16)",
            "ICMP Ping + Agente SNMPv2c",
            "Community somente-leitura: 'netspot'"
        ],
        "accent": ACCENT,
    },
    {
        "cx": 2245,
        "link": "100.0.3.0/24",
        "router_title": "router_lab3  (10.0.3.1/24)",
        "router_lines": ["Roteador de Distribuição • Quagga", "SNMPv2c ativo (community: 'netspot')"],
        "switch_title": "switch_lab3  (Switch L2)",
        "switch_lines": ["Comutação L2 • Spanning Tree (STP)"],
        "net_title": "Sub-rede Servidores (10.0.3.0/24)",
        "net_lines": [
            "10 Servidores Dedicados (10.0.3.2 – .11)",
            "3 Web • 2 App • 3 DB (PostgreSQL)",
            "2 DNS BIND9 (zonas A e reversas PTR)",
            "ICMP / TCP / HTTP / DNS + SNMPv2c"
        ],
        "accent": ACCENT_SEC,
    },
]

# Barramento ponto-a-ponto abaixo do router_core
draw.line([(1365, 665), (1365, 735)], fill=LINE, width=3)
draw.line([(485, 735), (2245, 735)], fill=LINE, width=3)

for col in cols:
    cx = col["cx"]
    # Enlace ponto-a-ponto -> Roteador
    draw_arrow([(cx, 735), (cx, 825)], label=f"Enlace {col['link']}", label_pos=(cx, 780))
    # Roteador
    draw_box(cx - 320, 825, 640, 125, col["router_title"], col["router_lines"], fill=(255, 255, 255), border_w=2, accent_bar=col["accent"])
    # Roteador -> Switch
    draw_arrow([(cx, 950), (cx, 1035)])
    # Switch L2
    draw_box(cx - 280, 1035, 560, 105, col["switch_title"], col["switch_lines"], fill=ALT_BG, border_w=2)
    # Switch -> Bloco de nós
    draw_arrow([(cx, 1140), (cx, 1230)])
    # Bloco de hosts/servidores
    draw_box(cx - 355, 1230, 710, 210, col["net_title"], col["net_lines"], fill=(255, 255, 255), border_w=3, accent_bar=col["accent"])

# Seta tracejada lateral de monitoramento lógico (entra no topo e sai na base da caixa "Monitoramento Ativo")
draw_arrow(
    [(1865, 307), (2905, 307), (2905, 750)],
    dashed=True, color=LINE_DASH, width=3
)
draw_arrow(
    [(2905, 1080), (2905, 1555), (2245, 1555), (2245, 1440)],
    dashed=True, color=LINE_DASH, width=3
)
# Ramificações tracejadas até Lab 2 e Lab 1
draw_arrow([(2245, 1555), (1365, 1555), (1365, 1440)], dashed=True, color=LINE_DASH, width=3)
draw_arrow([(1365, 1555), (485, 1555), (485, 1440)], dashed=True, color=LINE_DASH, width=3)

# Caixa explicativa lateral direita no corredor de monitoramento
draw_box(
    2690, 750, 430, 330,
    "Monitoramento Ativo",
    [
        "Fluxo lógico (L3/L4/L7)",
        "──────────────────────",
        "• ICMP Ping (RTT/Perda)",
        "• Sondagem TCP/HTTP/HTTPS",
        "• Resolução DNS (A / PTR)",
        "• SNMPv2c (UDP :161)",
        "• Community: 'netspot'",
        "• Zonas BIND9 completas"
    ],
    fill=CLUSTER_BG, border=BORDER, border_w=2
)

# Faixa comparativa inferior (40 hosts vs 126 hosts)
draw.rounded_rectangle([80, 1715, 3120, 2005], radius=12, fill=CLUSTER_BG, outline=CLUSTER_BORDER, width=2)
draw_box(
    120, 1755, 1460, 210,
    "Topologia Padrão  (Teste - Kathará/lab.conf)  —  40 Hosts Monitorados",
    [
        "47 elementos totais: 30 estações (pc1..pc30) + 10 servidores (web, app, db, dns) + 4 roteadores + 3 switches L2",
        "Zonas DNS diretas (db.lab.local) e reversas (db.10.0.1..3) em dns_server1 e dns_server2",
        "Agentes SNMPv2c ativos no boot em todos os nós e roteadores • Consumo estimado: ~2,0 GB a 3,0 GB de RAM"
    ],
    fill=(255, 255, 255), accent_bar=ACCENT_SEC
)
draw_box(
    1620, 1755, 1460, 210,
    "Topologia Escalada  (Teste - Kathará/Lab-126hosts)  —  126 Hosts Monitorados",
    [
        "Sub-rede 10.0.0.0/22 (equivalente a /25 cheio): 92 estações (pc1..pc92) + 31 servidores corporativos + 3 roteadores",
        "4 servidores BIND9 (dns_server1..4) • Daemon leve netspot_services.py (HTTP, HTTPS, TCP sem apt-get no boot)",
        "Validação de concorrência assíncrona (prefetch=32, Pool 35+30) e descoberta LAN CIDR-Aware (/20)"
    ],
    fill=(255, 255, 255), accent_bar=ACCENT
)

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
print(f"OK: Kathará salvo em '{OUT_PATH}' ({img.width}x{img.height} px, 300 DPI, P/B)")
