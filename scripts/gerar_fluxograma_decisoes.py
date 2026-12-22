#!/usr/bin/env python3
"""
Gerador da Figura 6 — Fluxograma das Decisões e Orquestração de Eventos (300 DPI).
Salva em 'Escrita_TCC/Escrita_latex/assets/image6.png'.
100% fiel ao fluxo real do NetSpot v1.2.1 (ciclo 10s, Circuit Breaker, Health Score real,
SLI, Anti-Flapping 4x/300s, Anti-Spam 120s, RabbitMQ Trigger no n8n:3.6.5).
"""

import math
import os
from PIL import Image, ImageChops, ImageDraw, ImageFont

WIDTH = 2200
HEIGHT = 3080
OUT_PATH = "Escrita_TCC/Escrita_latex/assets/image6.png"
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

font_title = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 36)
font_sub = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 19)
font_box_title = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 22)
font_box_sub = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 18)
font_label = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 16)
font_small = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 15)

BG = (255, 255, 255)
TEXT = (15, 15, 15)
TEXT_SUB = (70, 70, 70)
ACCENT = (35, 35, 35)
ACCENT_SEC = (70, 70, 70)
BORDER = (35, 35, 35)
HEADER_BG = (232, 232, 232)
SUB_BG = (246, 246, 246)
ALT_BG = (242, 242, 242)
LINE = (30, 30, 30)
LINE_DASH = (70, 70, 70)

img = Image.new("RGB", (WIDTH, HEIGHT), BG)
draw = ImageDraw.Draw(img)


def draw_rect(cx, y, w, h, title, lines, fill=(255, 255, 255), title_color=TEXT, text_color=TEXT_SUB, border=BORDER, bw=3, accent_bar=None, radius=12):
    x = cx - w // 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=border, width=bw)
    line_h = 26
    total_h = 34 + len(lines) * line_h
    cur_y = y + max(12, (h - total_h) // 2)
    tw = draw.textlength(title, font=font_box_title)
    assert tw <= w - 34, f"Título longo em '{title}': {tw} > {w - 34}"
    draw.text((cx - tw / 2, cur_y), title, fill=title_color, font=font_box_title)
    cur_y += 34
    for ln in lines:
        lw = draw.textlength(ln, font=font_box_sub)
        assert lw <= w - 34, f"Linha longa em '{title}': '{ln}' ({lw} > {w - 34})"
        draw.text((cx - lw / 2, cur_y), ln, fill=text_color, font=font_box_sub)
        cur_y += line_h


def draw_diamond(cx, cy, half_w, half_h, lines, fill=SUB_BG, border=BORDER):
    pts = [(cx, cy - half_h), (cx + half_w, cy), (cx, cy + half_h), (cx - half_w, cy)]
    draw.polygon(pts, fill=fill, outline=border, width=3)
    line_h = 26
    cur_y = cy - (len(lines) * line_h) // 2 + 2
    for idx, ln in enumerate(lines):
        fnt = font_box_title if idx == 0 else font_box_sub
        lw = draw.textlength(ln, font=fnt)
        assert lw <= half_w * 1.42, f"Texto largo no losango: '{ln}' ({lw} > {half_w * 1.42})"
        draw.text((cx - lw / 2, cur_y), ln, fill=TEXT, font=fnt)
        cur_y += line_h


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


def draw_arrow(points, color=LINE, width=3, label="", label_pos=None):
    for i in range(len(points) - 1):
        draw.line([points[i], points[i + 1]], fill=color, width=width)
    draw_arrowhead(points[-2], points[-1], color)
    if label:
        cx, cy = label_pos
        draw_pill(cx, cy, label, color=color if color != LINE else TEXT)


CX = 1100

# 1. Início (destaque claro HEADER_BG, estilo header_protocolo)
draw_rect(
    CX, 165, 960, 128,
    "Início do Ciclo de Polling  (MonitorEngine)",
    ["Scheduler assíncrono a cada 10s (NETSPOT_MONITOR_INTERVAL_SECONDS)", "Enfileira host_id em netspot.host_checks  •  prefetch = 32"],
    fill=HEADER_BG, title_color=TEXT, text_color=TEXT_SUB, border=BORDER, bw=3, radius=24
)

# 2. Losango Circuit Breaker
draw_arrow([(CX, 293), (CX, 355)])
draw_diamond(
    CX, 465, 420, 110,
    ["HostCircuitBreaker:", "Estado do host é OPEN?"],
    fill=SUB_BG, border=BORDER
)

# Ramo SIM (esquerda) -> Pausa Polling
draw_rect(
    360, 620, 520, 145,
    "Pausa Sondagem do Host",
    ["Backoff de 120s (5 falhas)", "Evita tempestade de sockets", "e sobrecarga de rede"],
    fill=ALT_BG, border=BORDER, bw=2
)
draw_arrow([(680, 465), (360, 465), (360, 620)], color=LINE, label="SIM (OPEN)", label_pos=(500, 465))

# Ramo NÃO (baixo) -> Executar Sondagens
draw_arrow([(CX, 575), (CX, 665)], color=LINE, label="NÃO (CLOSED / HALF-OPEN)", label_pos=(CX, 620))

# 3. Sondagens
draw_rect(
    CX, 665, 920, 125,
    "Executar Sondagens Assíncronas Concorrentes",
    ["ICMP Ping, Portas TCP, HTTP/HTTPS, Resolução DNS", "e SNMPv2c (mpModel=1, UDP :161, community 'netspot')"] ,
    fill=(255, 255, 255), accent_bar=ACCENT
)

# 4. Métricas
draw_arrow([(CX, 790), (CX, 855)])
draw_rect(
    CX, 855, 980, 145,
    "Calcular Métricas Analíticas  (Backend/metrics.py)",
    [
        "Health Score: Ping (45) + TCP (30) + HTTP (35) → 0..100%",
        "SLI (Taxa de sucesso 50 amostras & Disponibilidade 10m via Interval Merging)",
        "Jitter (RFC 3550) & Tendência de Latência (Regressão Linear OLS)"
    ],
    fill=(246, 246, 246), accent_bar=ACCENT_SEC
)

# 5. Classificar severidade
draw_arrow([(CX, 1000), (CX, 1065)])
draw_rect(
    CX, 1065, 980, 140,
    "Classificar Severidade & Causa Provável",
    [
        "HEALTHY (≥85%)  •  WARNING (65–84%)  •  DEGRADED (40–64%)  •  CRITICAL (<40%)",
        "Refinamento preventivo (SNMP, SLI < 95%/85%, Jitter ≥ 80ms) + Detecção ICMP bloqueado",
        "Histerese de falhas/sucessos consecutivos para evitar falsos alarmes"
    ],
    fill=(255, 255, 255), accent_bar=ACCENT
)

# 6. Decisão: Houve mudança ou alerta preventivo?
draw_arrow([(CX, 1205), (CX, 1275)])
draw_diamond(
    CX, 1405, 480, 130,
    ["Houve mudança de estado,", "falha confirmada (histerese)", "ou alerta preventivo?"],
    fill=(238, 238, 238), border=BORDER
)

# Ramo NÃO (direita) -> direto para Persistência final (x=1960)
draw_arrow(
    [(1580, 1405), (1960, 1405), (1960, 2860), (1600, 2860)],
    color=LINE_DASH, label="NÃO (Estável)", label_pos=(1775, 1405)
)

# Ramo SIM (baixo) -> Anti-Flapping / Anti-Spam
draw_arrow([(CX, 1535), (CX, 1620)], color=LINE, label="SIM (Evento)", label_pos=(CX, 1577))

# 7. Decisão: Anti-Flapping / Anti-Spam
draw_diamond(
    CX, 1750, 485, 130,
    ["Anti-Flapping (≥4x / 300s", "por host:event) ou", "Anti-Spam SHA-256 (120s)?"],
    fill=(242, 242, 242), border=BORDER
)

# Ramo SIM (esquerda) -> Suprimir notificação -> Persistência (folga limpa de 50px com a caixa central)
draw_rect(
    395, 1930, 450, 145,
    "Suprimir Notificação Duplicada",
    ["Preserva evento 'recovery'", "Evita fadiga de alertas (Alert Fatigue)", "e excesso de chamadas ao Telegram"],
    fill=(246, 246, 246), border=BORDER, accent_bar=ACCENT_SEC
)
draw_arrow([(615, 1750), (395, 1750), (395, 1930)], color=LINE, label="SIM (Suprimir)", label_pos=(500, 1750))
draw_arrow([(395, 2075), (395, 2852), (600, 2852)], color=LINE_DASH)

# Retorno do Pausa Polling -> desce fora das caixas em x=115 até o final/próximo ciclo
draw.line([(360, 765), (115, 765), (115, 2890), (600, 2890)], fill=LINE_DASH, width=3)
draw_arrowhead((585, 2890), (600, 2890), LINE_DASH)
draw_pill(115, 1350, "Aguarda próximo ciclo", color=TEXT)

# Ramo NÃO (baixo) -> Publicar RabbitMQ
draw_arrow([(CX, 1880), (CX, 1985)], color=LINE, label="NÃO (Evento Válido)", label_pos=(CX, 1932))

# 8. Publicar RabbitMQ (largura 860: x=670..1530, 50px de folga da caixa esquerda x=170..620)
draw_rect(
    CX, 1985, 860, 125,
    "Publicar Evento JSON Persistente no RabbitMQ",
    ["Fila: netspot.notifications  •  delivery_mode: PERSISTENT (2)", "Dead Letter Queue: netspot.dlq (DLX: netspot.dlx)"],
    fill=(255, 255, 255), accent_bar=ACCENT
)

# 9. n8n Automation Engine
draw_arrow([(CX, 2110), (CX, 2195)])
draw_rect(
    CX, 2195, 920, 130,
    "n8n Automation Engine  (netspot-n8n:3.6.5)",
    ["Nó RabbitMQ Trigger consome netspot.notifications (bootstrap via .env)", "Formata template HTML mobile-friendly com sanitização esc()"],
    fill=ALT_BG, border=BORDER, bw=2
)

# 10. Disparar Telegram (destaque claro HEADER_BG)
draw_arrow([(CX, 2325), (CX, 2420)])
draw_rect(
    CX, 2420, 860, 128,
    "Disparar Notificação via API do Telegram",
    ["Alertas Preventivos, Incidentes Abertos/Resolvidos,", "Alteração DNS, TTL Baixo, Saúde Crítica & Recuperação"],
    fill=HEADER_BG, title_color=TEXT, text_color=TEXT_SUB, border=BORDER, bw=3
)

# 11. Persistência Final
draw_arrow([(CX, 2548), (CX, 2795)])
draw_rect(
    CX, 2795, 1000, 145,
    "Persistir no PostgreSQL 15 & Atualizar Dashboard SPA",
    ["Grava CheckResult, SNMPMetric, Incident e Alert (transação atômica)", "Atualiza Cards 3D, Tabela NOC e alertas WCAG 2.1 AA sem recarregar"],
    fill=ALT_BG, border=BORDER, bw=3, radius=16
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
print(f"OK: Fluxograma (Imagem 6) salvo em '{OUT_PATH}' ({img.width}x{img.height} px, 300 DPI, P/B)")
