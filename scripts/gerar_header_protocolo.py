#!/usr/bin/env python3
"""
Gerador da imagem `header_protocolo.jpg` (300 DPI, monocromática P/B).
Salva em 'Escrita_TCC/Escrita_latex/assets/header_protocolo.jpg'.
Layout compacto, limpo e autoexplicativo (sem descrições redundantes,
sem título/rodapé e sem barras laterais), 100% fiel ao NetSpot v1.2.1.
"""

import os
from PIL import Image, ImageChops, ImageDraw, ImageFont

WIDTH = 3200
HEIGHT = 1700
OUT_PATH = "Escrita_TCC/Escrita_latex/assets/header_protocolo.jpg"
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

font_step_title = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 22)
font_step_sub = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 17)
font_panel_title = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 22)
font_panel_tag = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 17)
font_mono_bold = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono-Bold.ttf"), 19)
font_mono = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono.ttf"), 19)
font_mono_sm = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono.ttf"), 17)
font_chip = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono.ttf"), 16)
font_label = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 16)

BG = (255, 255, 255)
TEXT = (15, 15, 15)
SUB = (70, 70, 70)
BORDER = (35, 35, 35)
HEADER_BG = (232, 232, 232)
SUB_BG = (246, 246, 246)
DIVIDER = (205, 205, 205)
LINE = (30, 30, 30)

img = Image.new("RGB", (WIDTH, HEIGHT), BG)
draw = ImageDraw.Draw(img)

# =========================================================================
# 1. FLUXO COMPACTO (4 ETAPAS)
# =========================================================================
steps = [
    ("1. Coleta (FastAPI)", "ICMP • TCP • HTTP • DNS • SNMPv2c", (255, 255, 255)),
    ("2. Fila AMQP (RabbitMQ 3)", "PERSISTENT • Dead Letter Queue", (242, 242, 242)),
    ("3. Orquestração (n8n:3.6.5)", "RabbitMQ Trigger • esc()", (255, 255, 255)),
    ("4. Entrega", "Bot Telegram • Dashboard SPA", (242, 242, 242)),
]

sw, sh, sgap = 695, 108, 86
sx0, sy0 = 80, 80
for idx, (st_title, st_sub, fill_c) in enumerate(steps):
    x = sx0 + idx * (sw + sgap)
    draw.rounded_rectangle([x, sy0, x + sw, sy0 + sh], radius=10, fill=fill_c, outline=BORDER, width=3)
    tw = draw.textlength(st_title, font=font_step_title)
    sw_sub = draw.textlength(st_sub, font=font_step_sub)
    assert tw <= sw - 36, f"Título longo: {st_title}"
    assert sw_sub <= sw - 36, f"Subtítulo longo: {st_sub}"
    draw.text((x + (sw - tw) / 2, sy0 + 22), st_title, fill=TEXT, font=font_step_title)
    draw.text((x + (sw - sw_sub) / 2, sy0 + 60), st_sub, fill=SUB, font=font_step_sub)
    if idx < 3:
        ax1 = x + sw + 12
        ax2 = x + sw + sgap - 12
        ay = sy0 + sh // 2
        draw.line([(ax1, ay), (ax2, ay)], fill=LINE, width=3)
        draw.polygon([(ax2, ay), (ax2 - 14, ay - 9), (ax2 - 14, ay + 9)], fill=LINE)

# =========================================================================
# CONECTORES VERTICAIS SUTIS DO BARRAMENTO PARA OS BLOCOS
# =========================================================================
panel_y = 250
panel_h = 980
left_x, left_w = 80, 1420
right_x, right_w = 1580, 1540

# Seta discreta do passo 2 (AMQP) descendo até a moldura dos dois blocos
step2_cx = sx0 + 1 * (sw + sgap) + sw // 2
draw.line([(step2_cx, sy0 + sh), (step2_cx, 218)], fill=LINE, width=2)
draw.line([(left_x + left_w // 2, 218), (right_x + right_w // 2, 218)], fill=LINE, width=2)
draw.line([(left_x + left_w // 2, 218), (left_x + left_w // 2, panel_y)], fill=LINE, width=2)
draw.polygon([(left_x + left_w // 2, panel_y), (left_x + left_w // 2 - 8, panel_y - 12), (left_x + left_w // 2 + 8, panel_y - 12)], fill=LINE)
draw.line([(right_x + right_w // 2, 218), (right_x + right_w // 2, panel_y)], fill=LINE, width=2)
draw.polygon([(right_x + right_w // 2, panel_y), (right_x + right_w // 2 - 8, panel_y - 12), (right_x + right_w // 2 + 8, panel_y - 12)], fill=LINE)


def draw_panel_shell(x, y, w, h, title, tag):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=(255, 255, 255), outline=BORDER, width=3)
    hh = 72
    draw.rounded_rectangle([x + 2, y + 2, x + w - 2, y + hh], radius=10, fill=HEADER_BG)
    draw.rectangle([x + 2, y + hh - 14, x + w - 2, y + hh], fill=HEADER_BG)
    draw.line([x, y + hh, x + w, y + hh], fill=BORDER, width=2)
    draw.text((x + 32, y + 23), title, fill=TEXT, font=font_panel_title)
    tag_w = draw.textlength(tag, font=font_panel_tag)
    draw.text((x + w - tag_w - 32, y + 26), tag, fill=SUB, font=font_panel_tag)
    return hh


# =========================================================================
# 2. BLOCO ESQUERDO — CABEÇALHO AMQP & CONTROLE (TABELA LIMPA)
# =========================================================================
hh_l = draw_panel_shell(left_x, panel_y, left_w, panel_h, "AMQP HEADER", "Transporte & Controle")

header_rows = [
    ("routing_key", '"netspot.notifications" | "netspot.host_checks"'),
    ("delivery_mode", "PERSISTENT (2) — gravado em disco"),
    ("dlx → dlq", '"netspot.dlx" → "netspot.dlq"'),
    ("prefetch_count", "32  (NETSPOT_MQ_PREFETCH_COUNT)"),
    ("anti_flapping", "host:event  (≥4x / 300s • preserva recovery)"),
    ("anti_spam", "SHA-256 sem timestamp  (janela 120s)"),
    ("content_type", "application/json  (UTF-8)"),
]

row_start_y = panel_y + hh_l + 24
row_h = 84
key_col_x = left_x + 40
val_col_x = left_x + 390

for idx, (k, v) in enumerate(header_rows):
    ry = row_start_y + idx * row_h
    assert draw.textlength(k, font=font_mono_bold) <= val_col_x - key_col_x - 20, f"Key longa: {k}"
    assert draw.textlength(v, font=font_mono) <= (left_x + left_w - 40) - val_col_x, f"Val longo: {v}"
    draw.text((key_col_x, ry + 26), k, fill=TEXT, font=font_mono_bold)
    draw.text((val_col_x, ry + 26), v, fill=SUB, font=font_mono)
    if idx < len(header_rows) - 1:
        draw.line([left_x + 32, ry + row_h, left_x + left_w - 32, ry + row_h], fill=DIVIDER, width=2)

# Sub-bloco compacto com os tipos de evento (chips)
ev_box_y = panel_y + hh_l + 24 + len(header_rows) * row_h + 34
ev_box_h = panel_y + panel_h - ev_box_y - 34
draw.rounded_rectangle(
    [left_x + 32, ev_box_y, left_x + left_w - 32, ev_box_y + ev_box_h],
    radius=10, fill=SUB_BG, outline=DIVIDER, width=2
)
draw.text((left_x + 56, ev_box_y + 24), "VALORES DE event", fill=TEXT, font=font_label)

event_rows = [
    ["incident_opened", "incident_closed", "preventive_alert", "recovery"],
    ["failure_confirmed", "dns_change", "dns_ttl_low", "health_critical"],
]
chip_y = ev_box_y + 66
for row_items in event_rows:
    cx = left_x + 56
    total_avail = left_w - 112
    gap = 18
    chip_w = (total_avail - gap * (len(row_items) - 1)) // len(row_items)
    chip_h = 56
    for item in row_items:
        draw.rounded_rectangle(
            [cx, chip_y, cx + chip_w, chip_y + chip_h],
            radius=8, fill=(255, 255, 255), outline=(140, 140, 140), width=2
        )
        iw = draw.textlength(item, font=font_chip)
        assert iw <= chip_w - 16, f"Chip longo: {item}"
        draw.text((cx + (chip_w - iw) / 2, chip_y + 18), item, fill=TEXT, font=font_chip)
        cx += chip_w + gap
    chip_y += chip_h + 22

# =========================================================================
# 3. BLOCO DIREITO — JSON PAYLOAD (EXEMPLO REAL AUTOEXPLICATIVO)
# =========================================================================
hh_r = draw_panel_shell(right_x, panel_y, right_w, panel_h, "JSON PAYLOAD", "netspot.notifications")

# Bloco principal de código JSON
code_x = right_x + 32
code_y = panel_y + hh_r + 28
code_w = right_w - 64
code_h = 590
draw.rounded_rectangle([code_x, code_y, code_x + code_w, code_y + code_h], radius=10, fill=SUB_BG, outline=DIVIDER, width=2)

json_lines = [
    ("{", ""),
    ('  "event":', '"incident_opened",'),
    ('  "timestamp":', '"2026-12-22T15:18:00Z",'),
    ('  "host_name":', '"web_server1",'),
    ('  "host_address":', '"10.0.3.2",'),
    ('  "check_used":', '"HTTP",'),
    ('  "incident_type":', '"SERVICE_DOWN",'),
    ('  "old_status":', '"UP",'),
    ('  "new_status":', '"DOWN",'),
    ('  "fail_streak":', "3,"),
    ('  "health_score":', "35,"),
    ('  "severity":', '"CRITICAL",'),
    ('  "reason":', '"Porta TCP 8080 indisponível",'),
    ('  "duration_seconds":', "185"),
    ("}", ""),
]

jy = code_y + 28
j_step = 36
val_x = code_x + 335
for k, v in json_lines:
    if v:
        draw.text((code_x + 34, jy), k, fill=TEXT, font=font_mono_bold)
        assert draw.textlength(v, font=font_mono) <= (code_x + code_w - 34) - val_x, f"Valor JSON longo: {v}"
        draw.text((val_x, jy), v, fill=SUB, font=font_mono)
    else:
        draw.text((code_x + 34, jy), k, fill=TEXT, font=font_mono_bold)
    jy += j_step

# Sub-bloco inferior: Variantes compactas (host_checks e DNS)
var_y = code_y + code_h + 28
var_h = panel_y + panel_h - var_y - 34
draw.rounded_rectangle([code_x, var_y, code_x + code_w, var_y + var_h], radius=10, fill=(255, 255, 255), outline=DIVIDER, width=2)
draw.text((code_x + 28, var_y + 24), "VARIANTES COMPACTAS", fill=TEXT, font=font_label)

variants = [
    ("netspot.host_checks", '{"host_id": 42}'),
    ("dns_change / dns_ttl_low", '{"old_ip": "10.0.3.2", "new_ip": "10.0.3.12", "ttl": 30}'),
]

vy = var_y + 66
v_step = 68
for idx, (label, sample) in enumerate(variants):
    draw.rounded_rectangle([code_x + 24, vy, code_x + code_w - 24, vy + 52], radius=8, fill=SUB_BG, outline=DIVIDER, width=1)
    assert draw.textlength(label, font=font_label) <= 340, f"Label variante longo: {label}"
    draw.text((code_x + 42, vy + 16), label, fill=TEXT, font=font_label)
    sample_x = code_x + 365
    assert draw.textlength(sample, font=font_mono_sm) <= (code_x + code_w - 42) - sample_x, f"Sample longo: {sample}"
    draw.text((sample_x, vy + 16), sample, fill=SUB, font=font_mono_sm)
    vy += v_step

# =========================================================================
# SETA DE ENCAPSULAMENTO ENTRE AMQP HEADER E JSON PAYLOAD
# =========================================================================
mid_y = panel_y + panel_h // 2
draw.line([(left_x + left_w, mid_y), (right_x, mid_y)], fill=LINE, width=3)
draw.polygon([(right_x, mid_y), (right_x - 14, mid_y - 9), (right_x - 14, mid_y + 9)], fill=LINE)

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

img.save(OUT_PATH, "JPEG", quality=95, subsampling=0, optimize=True, dpi=(300, 300))
print(f"OK: header_protocolo salvo em '{OUT_PATH}' ({img.width}x{img.height} px, 300 DPI, P/B)")
