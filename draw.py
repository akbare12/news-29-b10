#!/usr/bin/env python3
"""Render Sunday 29 November 2026 — The World in One Day (Teal broadsheet).

Deterministic Pillow renderer producing a 1024x1024 PNG (entry.png) under 1 MiB.
Build-time only; main.py uses Python standard library only.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Canvas & Palette ("Teal broadsheet")
# ---------------------------------------------------------------------------
W, H = 1024, 1024

BG_TEAL = "#0B3D3A"
DARK_TEAL_MAP = "#072927"
CREAM = "#F5EFE0"
CREAM_ALT = "#EDE4CE"
TEXT_DARK = "#0B2B28"
TEXT_MUTED = "#2E5450"
TERRACOTTA = "#C4552D"
TERRACOTTA_DARK = "#9A3D1C"
RED_ALERT = "#E5484D"
WHITE = "#FFFFFF"

# Badge colors (high contrast, legible)
BADGE_COLORS = {
    "OFFICIAL": ("#0B5D4B", WHITE),
    "CONFIRMED": ("#1D5B79", WHITE),
    "REPORTED": ("#8C5A1E", WHITE),
    "CLAIM": ("#C4552D", WHITE),
}

# ---------------------------------------------------------------------------
# Fonts (Liberation Serif & Sans — deterministic absolute paths)
# ---------------------------------------------------------------------------
FONT_DIR_LIB = "/usr/share/fonts/truetype/liberation"
FONT_DIR_DJV = "/usr/share/fonts/truetype/dejavu"

FONT_PATHS = {
    "serif_bold": f"{FONT_DIR_LIB}/LiberationSerif-Bold.ttf",
    "serif_reg": f"{FONT_DIR_LIB}/LiberationSerif-Regular.ttf",
    "sans_bold": f"{FONT_DIR_LIB}/LiberationSans-Bold.ttf",
    "sans_reg": f"{FONT_DIR_LIB}/LiberationSans-Regular.ttf",
    "sans_italic": f"{FONT_DIR_LIB}/LiberationSans-Italic.ttf",
    "djv_bold": f"{FONT_DIR_DJV}/DejaVuSans-Bold.ttf",
    "djv_reg": f"{FONT_DIR_DJV}/DejaVuSans.ttf",
}

_FONT_CACHE = {}


def get_font(style: str, size: int) -> ImageFont.FreeTypeFont:
    key = (style, size)
    if key not in _FONT_CACHE:
        path = FONT_PATHS[style]
        if not os.path.exists(path):
            path = FONT_PATHS["djv_bold" if "bold" in style else "djv_reg"]
        _FONT_CACHE[key] = ImageFont.truetype(path, size)
    return _FONT_CACHE[key]


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int):
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        cw, _ = text_size(draw, cand, font)
        if cw <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_panel(draw: ImageDraw.ImageDraw, box, fill=CREAM, outline=TERRACOTTA, width=1, radius=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_badge(draw: ImageDraw.ImageDraw, x_right: int, y: int, label: str, status: str, font_size: int = 9):
    font = get_font("sans_bold", font_size)
    text = f"{label} · {status}" if label else status
    tw, th = text_size(draw, text, font)
    pad_x, pad_y = 5, 2
    bw = tw + pad_x * 2
    bh = th + pad_y * 2 + 1
    bg, fg = BADGE_COLORS.get(status, (TERRACOTTA, WHITE))
    x0 = x_right - bw
    draw.rounded_rectangle([x0, y, x_right, y + bh], radius=2, fill=bg)
    draw.text((x0 + pad_x, y + pad_y - 1), text, fill=fg, font=font)
    return x0


# ---------------------------------------------------------------------------
# 13 Recognisable Mini-Scenes (pure Pillow vector drawings)
# ---------------------------------------------------------------------------

def scene_spain(draw: ImageDraw.ImageDraw, box):
    """Card 1: Spanish Congress facade + seat semicircle diagram (PP blue, Vox green, Others ochre, PSOE red)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill="#EAE2CE", outline="#C4B69B", width=1)

    # Left half: Congreso de los Diputados neoclassical facade
    fx0, fy0, fx1, fy1 = x0 + 6, y0 + 8, x0 + int(w * 0.36), y1 - 8
    fw, fh = fx1 - fx0, fy1 - fy0
    # Sky
    draw.rectangle([fx0, fy0, fx1, fy1], fill="#D8E5E3")
    # Base steps
    base_y = fy1 - 6
    draw.rectangle([fx0 + 4, base_y, fx1 - 4, fy1 - 2], fill="#B8A990")
    draw.rectangle([fx0 + 8, base_y - 4, fx1 - 8, base_y], fill="#C9BC9F")
    # Building body
    draw.rectangle([fx0 + 10, fy0 + 24, fx1 - 10, base_y - 4], fill="#E6DBC4", outline="#8C7E66", width=1)
    # 6 Columns
    col_count = 6
    col_span = (fx1 - 16) - (fx0 + 16)
    for i in range(col_count):
        cx = fx0 + 16 + int(i * col_span / (col_count - 1))
        draw.rectangle([cx - 2, fy0 + 24, cx + 2, base_y - 4], fill="#F7F1E3", outline="#9A8B73", width=1)
    # Pediment triangle
    mid_x = (fx0 + fx1) // 2
    draw.polygon([(fx0 + 6, fy0 + 24), (mid_x, fy0 + 8), (fx1 - 6, fy0 + 24)],
                 fill="#D6C7AA", outline="#7A6C56")
    # Spanish flag tiny on top
    draw.line([(mid_x, fy0 + 8), (mid_x, fy0 + 1)], fill="#555555", width=1)
    draw.rectangle([mid_x, fy0 + 1, mid_x + 10, fy0 + 3], fill="#C60B1E")
    draw.rectangle([mid_x, fy0 + 3, mid_x + 10, fy0 + 5], fill="#FFC400")
    draw.rectangle([mid_x, fy0 + 5, mid_x + 10, fy0 + 7], fill="#C60B1E")

    # Right half: Hemicycle seat diagram (350 seats: PP+UPN=134 blue, Vox=52 green, Others=48 grey, PSOE=116 red)
    cx = x0 + int(w * 0.69)
    cy = y1 - 15
    r_outer = min(int(w * 0.27), h - 22)
    r_inner = int(r_outer * 0.48)

    total = 350
    # Draw dot rows in semicircle (5 concentric rows summing to 350)
    rows = [48, 60, 70, 80, 92]

    for r_idx, n_row in enumerate(rows):
        rad = r_inner + (r_outer - r_inner) * (r_idx / (len(rows) - 1))
        for j in range(n_row):
            frac = (j + 0.5) / n_row  # 0 (left) to 1 (right)
            angle = math.pi * (1.0 - frac)
            sx = cx + rad * math.cos(angle)
            sy = cy - rad * math.sin(angle)
            pos = frac * total
            if pos < 116:
                col = "#D63333"
            elif pos < 164:
                col = "#8A8D8F"
            elif pos < 298:
                col = "#1B6AC9"
            else:
                col = "#4EA832"
            draw.ellipse([sx - 1.5, sy - 1.5, sx + 1.5, sy + 1.5], fill=col)

    # Majority line at 176/350
    maj_angle = math.pi * (1.0 - 176.0 / 350.0)
    mx0 = cx + (r_inner - 3) * math.cos(maj_angle)
    my0 = cy - (r_inner - 3) * math.sin(maj_angle)
    mx1 = cx + (r_outer + 4) * math.cos(maj_angle)
    my1 = cy - (r_outer + 4) * math.sin(maj_angle)
    draw.line([(mx0, my0), (mx1, my1)], fill=TEXT_DARK, width=1)

    f_tiny = get_font("sans_bold", 8)
    s_maj = "186/350"
    smw, _ = text_size(draw, s_maj, f_tiny)
    draw.text((cx - smw // 2, cy - 10), s_maj, fill=TEXT_DARK, font=f_tiny)
    # Legend at bottom of right half
    leg_y = y1 - 11
    lx = x0 + int(w * 0.39)
    for col, txt in [("#1B6AC9", "PP+UPN 134"), ("#4EA832", "Vox 52"), ("#D63333", "PSOE 116")]:
        draw.rectangle([lx, leg_y + 2, lx + 6, leg_y + 8], fill=col)
        draw.text((lx + 8, leg_y), txt, fill=TEXT_DARK, font=get_font("sans_bold", 8))
        tw, _ = text_size(draw, txt, get_font("sans_bold", 8))
        lx += tw + 13


def scene_hormuz(draw: ImageDraw.ImageDraw, box):
    """Card 2: Strait of Hormuz — Iran coast top, Oman peninsula bottom, 3 tankers + naval mines."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # Deep maritime blue water
    draw.rectangle(box, fill="#164E63", outline="#0E3A4A", width=1)
    # Subtle water wave lines
    for wy in range(y0 + 18, y1 - 14, 11):
        draw.line([(x0 + 8, wy), (x1 - 8, wy)], fill="#1E6078", width=1)

    # Iran coastline (top)
    iran_poly = [
        (x0, y0), (x1, y0), (x1, y0 + 22),
        (x0 + int(w * 0.72), y0 + 26),
        (x0 + int(w * 0.45), y0 + 18),
        (x0 + int(w * 0.20), y0 + 24),
        (x0, y0 + 16),
    ]
    draw.polygon(iran_poly, fill="#D5C19B", outline="#9C8763")
    draw.text((x0 + 8, y0 + 3), "IRAN", fill=TEXT_DARK, font=get_font("sans_bold", 8))

    # Musandam / Oman peninsula (bottom)
    oman_poly = [
        (x0, y1), (x1, y1), (x1, y1 - 12),
        (x0 + int(w * 0.68), y1 - 14),
        (x0 + int(w * 0.50), y1 - 28),
        (x0 + int(w * 0.34), y1 - 14),
        (x0, y1 - 10),
    ]
    draw.polygon(oman_poly, fill="#D5C19B", outline="#9C8763")
    draw.text((x0 + int(w * 0.44), y1 - 12), "OMAN", fill=TEXT_DARK, font=get_font("sans_bold", 8))

    # 3 oil tankers in the strait
    tankers = [
        (x0 + int(w * 0.16), y0 + int(h * 0.44)),
        (x0 + int(w * 0.46), y0 + int(h * 0.38)),
        (x0 + int(w * 0.74), y0 + int(h * 0.50)),
    ]
    for tx, ty in tankers:
        # Hull
        draw.polygon([(tx - 16, ty), (tx + 14, ty), (tx + 18, ty - 5), (tx - 14, ty - 5)], fill="#334155", outline="#0F172A")
        draw.rectangle([tx - 13, ty - 8, tx + 8, ty - 5], fill="#B91C1C")
        # Bridge
        draw.rectangle([tx - 12, ty - 13, tx - 6, ty - 8], fill=WHITE)
        # Mine burst near bow
        mx, my = tx + 16, ty + 3
        draw.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill="#111827", outline=TERRACOTTA, width=1)
        for ang in range(0, 360, 60):
            rad = math.radians(ang)
            draw.line([(mx, my), (mx + 7 * math.cos(rad), my + 7 * math.sin(rad))], fill="#F97316", width=1)

    draw.text((x0 + int(w * 0.62), y0 + 3), "STRAIT OF HORMUZ", fill=TEXT_DARK, font=get_font("sans_bold", 8))


def scene_kyiv(draw: ImageDraw.ImageDraw, box):
    """Card 3: Kyiv skyline with golden domes + front-line dashed arc + olive branch ceasefire symbol."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # Twilight sky (Ukraine blue + warm horizon)
    draw.rectangle(box, fill="#1E4B7A", outline="#123152", width=1)
    draw.rectangle([x0, y0 + int(h * 0.55), x1, y1], fill="#D8B86A")

    # Kyiv skyline silhouette (left 60%)
    gy = y1 - 12
    draw.rectangle([x0, gy, x1, y1], fill="#1C3D38")
    # Buildings
    bldgs = [(10, 26, 16), (28, 34, 18), (50, 22, 14), (68, 30, 20), (92, 24, 18)]
    for bx, bh, bw in bldgs:
        draw.rectangle([x0 + bx, gy - bh, x0 + bx + bw, gy], fill="#1E293B")
    # St. Sophia cathedral + golden domes
    cx = x0 + 52
    draw.rectangle([cx - 18, gy - 26, cx + 18, gy], fill="#F5EFE0", outline="#8C7E66", width=1)
    for dx, dy, dr in [(-12, -26, 5), (0, -33, 7), (12, -26, 5)]:
        draw.ellipse([cx + dx - dr, gy + dy - dr, cx + dx + dr, gy + dy + dr], fill="#EAB308", outline="#92400E")
        draw.line([(cx + dx, gy + dy - dr - 4), (cx + dx, gy + dy - dr)], fill="#EAB308", width=1)

    # Front-line dashed curve on right side
    pts = [
        (x0 + int(w * 0.62), y0 + 10),
        (x0 + int(w * 0.70), y0 + int(h * 0.35)),
        (x0 + int(w * 0.66), y0 + int(h * 0.62)),
        (x0 + int(w * 0.78), y1 - 10),
    ]
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i + 1]], fill=RED_ALERT, width=2)

    # Peace olive-branch / ceasefire circle badge on far right
    ox, oy = x0 + int(w * 0.85), y0 + int(h * 0.42)
    draw.ellipse([ox - 16, oy - 16, ox + 16, oy + 16], fill=CREAM, outline=TERRACOTTA, width=2)
    # Olive branch stem + leaves
    draw.arc([ox - 10, oy - 9, ox + 10, oy + 11], start=20, end=190, fill="#15803D", width=2)
    for lx, ly in [(-6, -2), (-2, 4), (3, 5), (7, 1), (-4, 6), (2, -1)]:
        draw.ellipse([ox + lx - 3, oy + ly - 2, ox + lx + 3, oy + ly + 2], fill="#16A34A")


def scene_shenzhou(draw: ImageDraw.ImageDraw, box):
    """Card 4: Shenzhou-23 reentry capsule + big striped parachute over Inner Mongolia steppe."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill="#C5DCE6", outline="#8CAAB8", width=1)
    # Steppe ground
    gy = y1 - 14
    draw.rectangle([x0, gy, x1, y1], fill="#C8B084")
    # Parachute canopy
    cx = (x0 + x1) // 2
    py = y0 + 18
    draw.pieslice([cx - 22, py - 14, cx + 22, py + 16], start=180, end=360, fill=TERRACOTTA, outline=TEXT_DARK)
    draw.pieslice([cx - 10, py - 14, cx + 10, py + 16], start=180, end=360, fill=WHITE, outline=TEXT_DARK)
    # Suspension lines
    cap_y = gy - 14
    for dx in (-20, -8, 8, 20):
        draw.line([(cx + dx, py + 1), (cx, cap_y)], fill="#475569", width=1)
    # Capsule (bell shape)
    draw.polygon([(cx - 8, cap_y + 12), (cx + 8, cap_y + 12), (cx + 5, cap_y), (cx - 5, cap_y)],
                 fill="#E2E8F0", outline=TEXT_DARK)
    draw.rectangle([cx - 9, cap_y + 11, cx + 9, cap_y + 14], fill="#334155")  # heat shield
    # Tiny Pakistan + China accent dots on horizon
    draw.rectangle([x0 + 6, gy - 4, x0 + 16, gy], fill="#15803D")


def scene_swiss(draw: ImageDraw.ImageDraw, box):
    """Card 5: Swiss flag + ballot box with ballot paper."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill="#E8E1D0", outline="#B5A992", width=1)
    # Swiss flag left
    fx, fy = x0 + 8, y0 + 10
    draw.rectangle([fx, fy, fx + 24, fy + 24], fill="#D52B1E", outline="#8B1A12")
    draw.rectangle([fx + 9, fy + 4, fx + 15, fy + 20], fill=WHITE)
    draw.rectangle([fx + 4, fy + 9, fx + 20, fy + 15], fill=WHITE)
    # Ballot box right-center
    bx, by = x0 + 38, y0 + 28
    draw.rectangle([bx, by, bx + 38, by + 34], fill="#0B3D3A", outline=TEXT_DARK, width=1)
    draw.rectangle([bx + 6, by + 4, bx + 32, by + 8], fill="#041918")  # slot
    # Ballot paper dropping in
    draw.polygon([(bx + 10, by + 6), (bx + 28, by + 6), (bx + 32, by - 14), (bx + 14, by - 14)],
                 fill=WHITE, outline=TEXT_DARK)
    draw.text((bx + 16, by - 11), "YES", fill="#15803D", font=get_font("sans_bold", 7))
    draw.text((bx + 4, by + 16), "54.3%", fill=CREAM, font=get_font("sans_bold", 10))


def scene_jerusalem(draw: ImageDraw.ImageDraw, box):
    """Card 6: Jerusalem limestone skyline + peacekeeping shield."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill="#D5E4EC", outline="#9AB2BF", width=1)
    gy = y1 - 12
    draw.rectangle([x0, gy, x1, y1], fill="#C7B28E")
    # Old city stone wall & buildings
    draw.rectangle([x0 + 4, gy - 18, x0 + 54, gy], fill="#E6D8BC", outline="#8F7D5E")
    for wx in range(x0 + 8, x0 + 50, 8):
        draw.rectangle([wx, gy - 22, wx + 4, gy - 18], fill="#E6D8BC", outline="#8F7D5E")
    # Golden dome
    draw.pieslice([x0 + 18, gy - 36, x0 + 40, gy - 14], start=180, end=360, fill="#D97706", outline="#78350F")
    # Peacekeeping shield on right
    sx, sy = x1 - 20, y0 + 30
    draw.polygon([(sx, sy - 16), (sx + 13, sy - 11), (sx + 11, sy + 6), (sx, sy + 16), (sx - 11, sy + 6), (sx - 13, sy - 11)],
                 fill="#1D5B79", outline=WHITE)
    draw.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], outline=WHITE, width=1)


def scene_kohlu(draw: ImageDraw.ImageDraw, box):
    """Card 7: Balochistan mountains + coal mine tunnel entrance + mining cart."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill="#E3D4BE", outline="#A8957A", width=1)
    # Rugged mountains
    draw.polygon([(x0, y1 - 14), (x0 + 24, y0 + 12), (x0 + 50, y1 - 14)], fill="#8C735B", outline="#5E4B3A")
    draw.polygon([(x0 + 32, y1 - 14), (x0 + 62, y0 + 8), (x1, y1 - 14)], fill="#735D49", outline="#4A3A2C")
    # Ground
    draw.rectangle([x0, y1 - 14, x1, y1], fill="#5C4A3A")
    # Mine tunnel arch
    tx, ty = x0 + 30, y1 - 14
    draw.pieslice([tx - 14, ty - 24, tx + 14, ty + 4], start=180, end=360, fill="#1E293B", outline="#334155")
    draw.rectangle([tx - 14, ty - 12, tx + 14, ty], fill="#1E293B")
    # Timber beams
    draw.line([(tx - 12, ty), (tx - 12, ty - 16)], fill="#A16207", width=2)
    draw.line([(tx + 12, ty), (tx + 12, ty - 16)], fill="#A16207", width=2)
    draw.line([(tx - 14, ty - 16), (tx + 14, ty - 16)], fill="#A16207", width=2)
    # Coal cart on right
    cx, cy = x0 + 62, y1 - 16
    draw.polygon([(cx - 10, cy), (cx + 10, cy), (cx + 12, cy - 10), (cx - 12, cy - 10)], fill="#334155", outline="#0F172A")
    draw.ellipse([cx - 8, cy - 14, cx + 8, cy - 7], fill="#111827")  # coal heap
    draw.ellipse([cx - 8, cy - 1, cx - 3, cy + 4], fill="#94A3B8")
    draw.ellipse([cx + 3, cy - 1, cx + 8, cy + 4], fill="#94A3B8")


def scene_sudan(draw: ImageDraw.ImageDraw, box):
    """Card 8: West Kordofan desert horizon + drone silhouette + smoke plumes."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill="#DFB88C", outline="#A88258", width=1)
    # Desert ground
    gy = y1 - 18
    draw.rectangle([x0, gy, x1, y1], fill="#B98A54")
    # Small low building & car silhouette
    draw.rectangle([x0 + 10, gy - 12, x0 + 34, gy], fill="#7C5A37", outline="#4A351E")
    draw.rectangle([x0 + 52, gy - 7, x0 + 70, gy - 2], fill="#334155")
    draw.ellipse([x0 + 54, gy - 3, x0 + 59, gy + 2], fill="#111827")
    draw.ellipse([x0 + 63, gy - 3, x0 + 68, gy + 2], fill="#111827")
    # Smoke plumes
    for sx, sy, sr in [(24, 24, 7), (28, 16, 6), (60, 22, 6), (64, 15, 5)]:
        draw.ellipse([x0 + sx - sr, y0 + sy - sr, x0 + sx + sr, y0 + sy + sr], fill="#64748B")
    # Drone silhouette top-center
    dx, dy = (x0 + x1) // 2, y0 + 12
    draw.line([(dx - 16, dy), (dx + 16, dy)], fill="#0F172A", width=2)
    draw.line([(dx, dy - 4), (dx, dy + 5)], fill="#0F172A", width=2)
    draw.line([(dx - 4, dy + 4), (dx + 4, dy + 4)], fill="#0F172A", width=1)


def scene_crete(draw: ImageDraw.ImageDraw, box):
    """Card 9: Mediterranean waves + migrant boat approaching Crete rocky cliffs."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill="#BCE0F0", outline="#7EAEC4", width=1)
    # Sea
    sy = y0 + 34
    draw.rectangle([x0, sy, x1, y1], fill="#1B6B93")
    # Crete island cliff on right
    draw.polygon([(x1 - 28, sy + 6), (x1 - 18, sy - 16), (x1, sy - 20), (x1, sy + 6)], fill="#D5C19B", outline="#8C7A5B")
    # White Greek house on cliff
    draw.rectangle([x1 - 14, sy - 22, x1 - 5, sy - 15], fill=WHITE, outline="#64748B")
    draw.rectangle([x1 - 14, sy - 24, x1 - 5, sy - 22], fill="#1D4ED8")
    # Migrant boat on left
    bx, by = x0 + 28, sy + 14
    draw.polygon([(bx - 18, by - 4), (bx + 18, by - 4), (bx + 13, by + 4), (bx - 14, by + 4)], fill=TERRACOTTA, outline=TEXT_DARK)
    # Tiny silhouettes inside boat
    for px in range(bx - 12, bx + 13, 5):
        draw.ellipse([px - 1, by - 9, px + 2, by - 5], fill=TEXT_DARK)
    # Waves
    for wy in (sy + 8, sy + 20, sy + 30):
        draw.line([(x0 + 4, wy), (x1 - 4, wy)], fill="#60A5FA", width=1)


def scene_bangladesh(draw: ImageDraw.ImageDraw, box):
    """Card 10: Shariatpur street + barricade + Bangladesh flag accent."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill="#DCE2D5", outline="#9AA692", width=1)
    gy = y1 - 16
    draw.rectangle([x0, gy, x1, y1], fill="#64748B")  # road
    # Town buildings background
    draw.rectangle([x0 + 6, gy - 26, x0 + 28, gy], fill="#CBD5E1", outline="#64748B")
    draw.rectangle([x0 + 54, gy - 32, x0 + 78, gy], fill="#CBD5E1", outline="#64748B")
    # Street barricade (striped barrier)
    bx0, by0, bx1, by1 = x0 + 18, gy - 10, x0 + 66, gy - 2
    draw.rectangle([bx0, by0, bx1, by1], fill=TERRACOTTA, outline=TEXT_DARK)
    for sx in range(bx0 + 4, bx1 - 4, 10):
        draw.rectangle([sx, by0, sx + 4, by1], fill=CREAM)
    # Bangladesh flag top-left
    draw.rectangle([x0 + 8, y0 + 6, x0 + 26, y0 + 18], fill="#006A4E", outline="#004D38")
    draw.ellipse([x0 + 13, y0 + 9, x0 + 20, y0 + 16], fill="#F42A41")


def scene_davis_cup(draw: ImageDraw.ImageDraw, box):
    """Card 11: Davis Cup silver salad-bowl trophy + tennis ball + Italian tricolor."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # Indoor court blue
    draw.rectangle(box, fill="#1E4E79", outline="#103252", width=1)
    # Court lines
    draw.line([(x0 + 6, y1 - 14), (x1 - 6, y1 - 14)], fill=WHITE, width=1)
    draw.line([(x0 + 12, y1 - 24), (x1 - 12, y1 - 24)], fill="#93C5FD", width=1)
    # Italian tricolor banner top
    tw = w // 3
    draw.rectangle([x0 + 1, y0 + 1, x0 + tw, y0 + 8], fill="#009246")
    draw.rectangle([x0 + tw, y0 + 1, x0 + 2 * tw, y0 + 8], fill=WHITE)
    draw.rectangle([x0 + 2 * tw, y0 + 1, x1 - 1, y0 + 8], fill="#CE2B37")
    # Silver Davis Cup trophy center
    cx, cy = (x0 + x1) // 2, y0 + 36
    # Pedestal (tiered dark wood)
    draw.rectangle([cx - 14, cy + 16, cx + 14, cy + 22], fill="#451A03", outline="#92400E")
    draw.rectangle([cx - 10, cy + 10, cx + 10, cy + 16], fill="#78350F", outline="#B45309")
    # Silver bowl
    draw.pieslice([cx - 18, cy - 12, cx + 18, cy + 14], start=0, end=180, fill="#E2E8F0", outline="#64748B")
    draw.rectangle([cx - 18, cy - 2, cx + 18, cy + 2], fill="#F8FAFC", outline="#64748B")
    # Tennis ball right
    draw.ellipse([x1 - 20, y1 - 24, x1 - 8, y1 - 12], fill="#D9F99D", outline="#65A30D")


def scene_quito(draw: ImageDraw.ImageDraw, box):
    """Card 12: Andes peak (Pichincha) + Ecuador flag bar + ballot box."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill="#CFE3EE", outline="#8EAAB8", width=1)
    # Ecuador flag stripe top
    draw.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 6], fill="#FFD100")
    draw.rectangle([x0 + 1, y0 + 6, x1 - 1, y0 + 9], fill="#0033A0")
    draw.rectangle([x0 + 1, y0 + 9, x1 - 1, y0 + 12], fill="#EF3340")
    # Andes mountains
    gy = y1 - 14
    draw.polygon([(x0, gy), (x0 + 26, y0 + 18), (x0 + 52, gy)], fill="#5A7D6C", outline="#385447")
    draw.polygon([(x0 + 34, gy), (x0 + 66, y0 + 22), (x1, gy)], fill="#4A6B5C", outline="#2E473B")
    # Snow cap
    draw.polygon([(x0 + 19, y0 + 26), (x0 + 26, y0 + 18), (x0 + 33, y0 + 26)], fill=WHITE)
    draw.rectangle([x0, gy, x1, y1], fill="#8C9E7A")
    # Ballot box foreground right
    bx, by = x0 + 44, y1 - 32
    draw.rectangle([bx, by, bx + 30, by + 24], fill=CREAM, outline=TEXT_DARK, width=1)
    draw.line([(bx + 6, by + 4), (bx + 24, by + 4)], fill=TEXT_DARK, width=2)
    draw.rectangle([bx + 10, by - 7, bx + 20, by + 4], fill=WHITE, outline=TERRACOTTA)
    draw.text((bx + 3, by + 10), "39.9%", fill=TERRACOTTA, font=get_font("sans_bold", 8))


def scene_cygnus(draw: ImageDraw.ImageDraw, box):
    """Card 13: Cape Canaveral Falcon 9 + Cygnus XL rocket launch with flame plume."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # Deep Florida sky
    draw.rectangle(box, fill="#0F2942", outline="#081A2B", width=1)
    # Stars
    for sx, sy in [(12, 12), (24, 22), (68, 14), (74, 28), (16, 36)]:
        draw.point((x0 + sx, y0 + sy), fill=WHITE)
    # Launch pad tower left
    draw.rectangle([x0 + 16, y1 - 36, x0 + 24, y1 - 4], fill="#64748B", outline="#334155")
    draw.rectangle([x0, y1 - 8, x1, y1], fill="#1E3A2F")
    # Exhaust plume
    cx = (x0 + x1) // 2 + 6
    draw.polygon([(cx - 4, y1 - 24), (cx + 4, y1 - 24), (cx + 14, y1 - 4), (cx - 14, y1 - 4)], fill="#F97316")
    draw.polygon([(cx - 2, y1 - 24), (cx + 2, y1 - 24), (cx + 7, y1 - 8), (cx - 7, y1 - 8)], fill="#FDE047")
    # Rocket body
    draw.rectangle([cx - 4, y0 + 16, cx + 4, y1 - 24], fill=WHITE, outline="#94A3B8")
    # Nose fairing
    draw.polygon([(cx - 5, y0 + 16), (cx, y0 + 6), (cx + 5, y0 + 16)], fill="#E2E8F0", outline="#64748B")
    # Grid fins / base
    draw.rectangle([cx - 5, y1 - 27, cx + 5, y1 - 24], fill="#1E293B")


# ---------------------------------------------------------------------------
# World Map Silhouette + 13 Numbered Terracotta Pins
# ---------------------------------------------------------------------------

# Simplified deterministic world continent polygons in (lon, lat) degrees
CONTINENTS = [
    # North America
    [(-166, 65), (-140, 70), (-95, 72), (-62, 52), (-75, 35), (-82, 25),
     (-97, 26), (-88, 15), (-80, 9), (-105, 20), (-118, 33), (-125, 49), (-150, 60)],
    # Greenland
    [(-52, 60), (-20, 72), (-25, 82), (-58, 78)],
    # South America
    [(-78, 10), (-60, 10), (-35, -6), (-38, -22), (-55, -36), (-68, -54),
     (-75, -46), (-72, -18), (-81, -4)],
    # Europe
    [(-10, 36), (0, 43), (-5, 48), (8, 55), (10, 62), (28, 70), (48, 66),
     (55, 52), (40, 46), (28, 41), (18, 40), (12, 44), (4, 43), (-5, 36)],
    # UK/Ireland
    [(-6, 50), (2, 51), (-2, 58), (-7, 55)],
    # Africa
    [(-17, 15), (-6, 36), (11, 37), (32, 31), (43, 12), (51, 11), (40, -10),
     (33, -26), (18, -34), (12, -16), (8, 4), (-8, 5)],
    # Asia + Middle East
    [(27, 41), (42, 42), (55, 52), (65, 68), (110, 73), (170, 66), (160, 54),
     (140, 50), (130, 35), (120, 23), (108, 12), (100, 14), (92, 22), (80, 8),
     (68, 24), (56, 26), (59, 22), (44, 13), (35, 30), (35, 37)],
    # Japan
    [(130, 32), (141, 36), (145, 44), (138, 42), (131, 34)],
    # Indonesia / SE Asia islands
    [(96, 5), (106, -6), (120, -8), (118, 1), (105, -2)],
    # Australia
    [(114, -22), (132, -12), (142, -11), (153, -27), (148, -38), (136, -35), (115, -34)],
    # New Zealand
    [(167, -46), (177, -36), (178, -41), (170, -47)],
]

# 13 pins: (num, name, lon, lat, label_dx, label_dy)
MAP_PINS = [
    (1, "Madrid", -3.7, 40.4),
    (2, "Hormuz", 56.3, 26.5),
    (3, "Kyiv", 30.5, 50.4),
    (4, "Inner Mongolia", 111.7, 41.5),
    (5, "Bern", 7.4, 46.9),
    (6, "Jerusalem", 35.2, 31.8),
    (7, "Kohlu", 69.2, 29.9),
    (8, "West Kordofan", 28.4, 11.7),
    (9, "Crete", 24.9, 35.2),
    (10, "Shariatpur", 90.4, 23.2),
    (11, "Bologna", 11.3, 44.5),
    (12, "Quito", -78.5, -0.2),
    (13, "Cape Canaveral", -80.6, 28.4),
]


def project_lonlat(lon: float, lat: float, box):
    x0, y0, x1, y1 = box
    # Equirectangular projection cropped to lon [-170, 182], lat [-56, 84] so Greenland stays inside
    px = x0 + (lon - (-170.0)) / (182.0 - (-170.0)) * (x1 - x0)
    py = y0 + (84.0 - lat) / (84.0 - (-56.0)) * (y1 - y0)
    return px, py


def draw_world_map(draw: ImageDraw.ImageDraw, map_box):
    x0, y0, x1, y1 = map_box
    draw.rectangle(map_box, fill=DARK_TEAL_MAP, outline="#1D5A56", width=1)

    # Subtle graticule lines
    for lon in range(-120, 180, 60):
        gx, _ = project_lonlat(lon, 0, map_box)
        draw.line([(gx, y0), (gx, y1)], fill="#103C39", width=1)
    for lat in (-30, 0, 30, 60):
        _, gy = project_lonlat(0, lat, map_box)
        draw.line([(x0, gy), (x1, gy)], fill="#103C39", width=1)

    # Continents in cream
    for poly in CONTINENTS:
        pts = [project_lonlat(lon, lat, map_box) for lon, lat in poly]
        draw.polygon(pts, fill=CREAM, outline="#C4B69B")

    # Small manual nudge for dense Europe/Med/Middle East pins so circles never collide
    nudges = {
        1: (-7, 3),    # Madrid
        5: (-4, -8),   # Bern
        11: (7, -2),   # Bologna
        9: (0, 8),     # Crete
        6: (7, 4),     # Jerusalem
        3: (5, -8),    # Kyiv
        2: (1, 5),     # Hormuz
        7: (4, -3),    # Kohlu
    }

    f_pin = get_font("sans_bold", 8)
    for num, _name, lon, lat in MAP_PINS:
        px, py = project_lonlat(lon, lat, map_box)
        dx, dy = nudges.get(num, (0, 0))
        cx, cy = px + dx, py + dy
        if dx != 0 or dy != 0:
            draw.line([(px, py), (cx, cy)], fill=TERRACOTTA, width=1)
        r = 7 if num >= 10 else 6
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TERRACOTTA, outline=CREAM, width=1)
        s = str(num)
        tw, th = text_size(draw, s, f_pin)
        draw.text((cx - tw / 2, cy - th / 2 - 1), s, fill=WHITE, font=f_pin)


# ---------------------------------------------------------------------------
# Card Content Data (Exact facts from specification)
# ---------------------------------------------------------------------------

GRID_CARDS = [
    {
        "num": 4,
        "city": "Inner Mongolia",
        "region": "Asia-Pacific",
        "tag": "SPACE",
        "status": "OFFICIAL",
        "headline": "Shenzhou-23 lands with Pakistan's first astronaut",
        "body": "189 days in orbit for two of the three crew. 21:21 UTC landing.",
        "callout": "LANDED 21:21 UTC",
        "sources": "Xinhua · CMSA · RTHK",
        "scene": scene_shenzhou,
    },
    {
        "num": 5,
        "city": "Bern",
        "region": "Europe",
        "tag": "REFERENDUM",
        "status": "OFFICIAL",
        "headline": "Swiss voters ease limits on arms exports",
        "body": "54.3% yes in the national referendum. 11:00 UTC polls close.",
        "callout": "54.3% YES",
        "sources": "swissinfo · AFP",
        "scene": scene_swiss,
    },
    {
        "num": 6,
        "city": "Jerusalem",
        "region": "Middle East",
        "tag": "SECURITY",
        "status": "OFFICIAL",
        "headline": "Israel backs pilot deployment of Gaza stabilisation force",
        "body": "Its task: disarm Hamas. Ben-Gvir votes no. Sun 29 Nov.",
        "callout": "PILOT APPROVED",
        "sources": "France 24 · CNBC · Arab News",
        "scene": scene_jerusalem,
    },
    {
        "num": 7,
        "city": "Kohlu, Pakistan",
        "region": "South Asia",
        "tag": "ATTACK",
        "status": "CONFIRMED",
        "headline": "Gunmen kill 11 coal miners in Balochistan",
        "body": "11 dead, taken from two trucks, police say. Sun 29 Nov.",
        "callout": "11 MINERS KILLED",
        "sources": "Reuters · Dawn · Arab News",
        "scene": scene_kohlu,
    },
    {
        "num": 8,
        "city": "West Kordofan, Sudan",
        "region": "Africa",
        "tag": "CONFLICT",
        "status": "REPORTED",
        "headline": "Drone strikes kill 14 civilians in Sudan",
        "body": "14 dead: 8 in a car, 6 in a restaurant. Sun 29 Nov.",
        "callout": "14 KILLED",
        "sources": "AFP · Sudan Tribune",
        "scene": scene_sudan,
    },
    {
        "num": 9,
        "city": "Crete, Greece",
        "region": "Europe",
        "tag": "MIGRATION",
        "status": "OFFICIAL",
        "headline": "Crete sees 2,027 migrant arrivals in one day",
        "body": "2,027 in 24 h, most this year, minister says. Sun 29 Nov.",
        "callout": "2,027 ARRIVALS",
        "sources": "Kathimerini · AA · Greek Herald",
        "scene": scene_crete,
    },
    {
        "num": 10,
        "city": "Shariatpur, Bangladesh",
        "region": "South Asia",
        "tag": "UNREST",
        "status": "CONFIRMED",
        "headline": "Lockdown clashes kill 2 in Bangladesh",
        "body": "2 dead as Awami League lockdown begins. Sun 29 Nov.",
        "callout": "2 KILLED",
        "sources": "Dhaka Tribune · TBS · ANI",
        "scene": scene_bangladesh,
    },
    {
        "num": 11,
        "city": "Bologna, Italy",
        "region": "Europe",
        "tag": "SPORT",
        "status": "OFFICIAL",
        "headline": "Italy beat Spain to win a 4th straight Davis Cup",
        "body": "Italy 2-1 Spain, their 4th title in a row. About 22:00 UTC.",
        "callout": "ITALY 2-1 SPAIN",
        "sources": "ITF · Tennis Majors",
        "scene": scene_davis_cup,
    },
    {
        "num": 12,
        "city": "Quito, Ecuador",
        "region": "Latin America",
        "tag": "ELECTION",
        "status": "CONFIRMED",
        "headline": "Ecuador votes early for mayors; Quito mayor Muñoz leads",
        "body": "39.9% for Muñoz; 79% of tallies counted. 22:00 UTC polls close.",
        "callout": "PARTIAL COUNT",
        "sources": "Primicias · Vistazo · Extra",
        "scene": scene_quito,
    },
    {
        "num": 13,
        "city": "Cape Canaveral, USA",
        "region": "North America",
        "tag": "SPACE",
        "status": "OFFICIAL",
        "headline": "SpaceX launches Cygnus XL cargo ship to the ISS",
        "body": "About 11,000 lb of cargo; due at ISS 1 Dec. 15:47 UTC launch.",
        "callout": "LAUNCHED 15:47 UTC",
        "sources": "NASA · SpaceX · Space.com",
        "scene": scene_cygnus,
    },
]

BRIEFS = [
    "14. Kyiv: 101 of 140 Russian drones downed (Air Force)",
    "15. Ukraine: Russian strikes kill at least 3 (AP)",
    "16. Moscow: says it downed 1,017 drones — CLAIM (MoD)",
    "17. Russia: drones hit a rubber factory (Kyiv Independent)",
    "18. Albania: second day of street clashes (Euronews)",
    "19. Moldova: Gagauzia elects a governor (Moldova 1)",
    "20. Vatican: Pope Leo XIV opens Advent (Vatican News)",
    "21. Football: Arsenal 2-2 Man City (Premier League)",
    "22. Rugby: France beat South Africa 40-34 (AP)",
    "23. MotoGP: Fernandez wins in Valencia (MotoGP)",
    "24. Chess: Sindarov leads Gukesh 3-2 in Geneva (FIDE)",
    "25. Israel: Netanyahu-Eisenkot talks fail (Reuters)",
    "26. Riyadh: says it downed 3 missiles — CLAIM (Coalition)",
    "27. Pakistan: to send troops to Saudi Arabia (AP)",
    "28. Gulf: US says it hit Iran mine boat — CLAIM (CENTCOM)",
    "29. Iran: says US drone hit a fishing boat — CLAIM (Xinhua)",
    "30. Jordan: church attack toll rises to 10 (Petra)",
    "31. OPEC+: puts off 2027 quotas until June (OPEC)",
    "32. Formula 1: Antonelli wins Qatar Grand Prix (F1)",
    "33. Kazakhstan: council elections, 58.6% turnout (CEC)",
    "34. Libya: recalls its ambassador to Ukraine (AA)",
    "35. Algeria: FLN leads local election results (ANIE)",
    "36. DR Congo: Ebola deaths pass 6,000 (AFP)",
    "37. Karachi: building collapse toll rises to 16 (Dawn)",
    "38. India: highway crash kills 13 pilgrims (Police)",
    "39. Seoul: Kim-Xi summit not confirmed (Korea Times)",
    "40. China: rocket puts 4 satellites in orbit (Xinhua)",
    "41. Cricket: NZ lead India by 243 runs (Cricinfo)",
    "42. United States: storms delay over 5,000 flights (AP)",
    "43. Skiing: Shiffrin's 100th slalom podium (AP)",
]

REGIONS = [
    ("Europe", 11),
    ("Middle East", 9),
    ("Eastern Europe", 5),
    ("South Asia", 4),
    ("Africa", 4),
    ("North America", 3),
    ("East Asia", 2),
    ("Asia-Pacific", 1),
    ("Latin America", 1),
    ("Central Asia", 1),
    ("Global", 1),
    ("Oceania", 1),
]

KPIS = [
    ("79%", "turnout Spain"),
    ("11", "miners killed"),
    ("14", "killed Sudan"),
    ("11,000 lb", "Cygnus cargo"),
    ("189 days", "Shenzhou"),
    ("5,000", "flights delayed"),
]


# ---------------------------------------------------------------------------
# Section Renderers
# ---------------------------------------------------------------------------

def render_top_header(draw: ImageDraw.ImageDraw):
    box = [8, 8, 1016, 28]
    draw_panel(draw, box, fill=CREAM, outline=TERRACOTTA, width=1, radius=2)
    f = get_font("sans_bold", 10)
    left_txt = "SUNDAY 29 NOVEMBER 2026 · THE WORLD IN ONE DAY"
    right_txt = "43 STORIES · 12 REGIONS · 13 DRAWN SCENES"
    draw.text((16, 12), left_txt, fill=TEXT_DARK, font=f)
    rw, _ = text_size(draw, right_txt, f)
    draw.text((1008 - rw, 12), right_txt, fill=TERRACOTTA_DARK, font=f)


def render_masthead(draw: ImageDraw.ImageDraw):
    box = [8, 32, 1016, 80]
    draw_panel(draw, box, fill=CREAM, outline=TERRACOTTA, width=2, radius=3)

    f_title = get_font("serif_bold", 27)
    title = "THE WORLD IN ONE DAY"
    tw, _ = text_size(draw, title, f_title)
    draw.text(((W - tw) // 2, 34), title, fill=TEXT_DARK, font=f_title)

    # Decorative terracotta rules flanking title
    rule_y = 48
    draw.line([(20, rule_y), ((W - tw) // 2 - 14, rule_y)], fill=TERRACOTTA, width=2)
    draw.line([((W + tw) // 2 + 14, rule_y), (1004, rule_y)], fill=TERRACOTTA, width=2)

    f_sub = get_font("sans_bold", 11)
    sub = "Spain swings right · Hormuz mines claimed · Kyiv offers ceasefire"
    sw, _ = text_size(draw, sub, f_sub)
    draw.text(((W - sw) // 2, 64), sub, fill=TERRACOTTA_DARK, font=f_sub)

    f_utc = get_font("sans_italic", 10)
    utc_txt = "All times UTC"
    uw, _ = text_size(draw, utc_txt, f_utc)
    draw.text((1006 - uw, 64), utc_txt, fill=TEXT_MUTED, font=f_utc)


def render_utc_strip(draw: ImageDraw.ImageDraw):
    box = [8, 84, 1016, 103]
    draw_panel(draw, box, fill=CREAM_ALT, outline=TERRACOTTA, width=1, radius=2)
    f = get_font("sans_bold", 9)
    strip = (
        "08:00 Zelensky ceasefire offer  ·  11:00 Swiss polls shut  ·  "
        "15:47 Cygnus launch  ·  19:00 Spain polls shut  ·  "
        "21:21 Shenzhou lands  ·  22:00 Italy win Davis Cup / Ecuador polls shut"
    )
    sw, _ = text_size(draw, strip, f)
    draw.text(((W - sw) // 2, 88), strip, fill=TEXT_DARK, font=f)


def render_hero_row(draw: ImageDraw.ImageDraw):
    y0, y1 = 107, 285
    # 40% / 30% / 30% across 1008px with 6px gaps
    c1 = [8, y0, 406, y1]
    c2 = [412, y0, 711, y1]
    c3 = [717, y0, 1016, y1]

    # --- Card 1: Spain ---
    draw_panel(draw, c1, fill=CREAM, outline=TERRACOTTA, width=1, radius=3)
    draw.text((c1[0] + 7, y0 + 6), "#1  Madrid · Europe", fill=TERRACOTTA_DARK, font=get_font("sans_bold", 10))
    draw_badge(draw, c1[2] - 6, y0 + 4, "ELECTION", "OFFICIAL", 9)

    f_h1 = get_font("serif_bold", 16)
    lines = wrap_text(draw, "Spain's right wins 186 of 350 seats; Sánchez concedes", f_h1, c1[2] - c1[0] - 14)
    ty = y0 + 21
    for ln in lines[:2]:
        draw.text((c1[0] + 7, ty), ln, fill=TEXT_DARK, font=f_h1)
        ty += 17

    scene_spain(draw, [c1[0] + 7, ty + 2, c1[2] - 7, ty + 72])
    by = ty + 76
    f_b = get_font("sans_reg", 10)
    f_bb = get_font("sans_bold", 10)
    draw.text((c1[0] + 7, by), "PP 132 + UPN 2 · Vox 52 · Others 48 · PSOE 116 (majority: 176).", fill=TEXT_DARK, font=f_bb)
    draw.text((c1[0] + 7, by + 13), "WHY IT MATTERS: Ends Sánchez's 8 years in power. Congress meets 23 Dec.", fill=TEXT_DARK, font=f_b)
    draw.text((c1[0] + 7, by + 26), "Reports: turnout over 79%, highest since 1982 · 19:00 UTC polls close.", fill=TERRACOTTA_DARK, font=f_bb)
    draw.text((c1[0] + 7, y1 - 14), "Sources: Interior Ministry · RTÉ · CNN · France 24", fill=TEXT_MUTED, font=get_font("sans_reg", 9))

    # --- Card 2: Hormuz ---
    draw_panel(draw, c2, fill=CREAM, outline=TERRACOTTA, width=1, radius=3)
    draw.text((c2[0] + 7, y0 + 6), "#2  Strait of Hormuz · Middle East", fill=TERRACOTTA_DARK, font=get_font("sans_bold", 10))
    draw_badge(draw, c2[2] - 6, y0 + 4, "CONFLICT", "CLAIM", 9)

    f_h2 = get_font("serif_bold", 15)
    lines = wrap_text(draw, "Iran's Guards say 3 tankers hit mines in Hormuz", f_h2, c2[2] - c2[0] - 14)
    ty = y0 + 21
    for ln in lines[:2]:
        draw.text((c2[0] + 7, ty), ln, fill=TEXT_DARK, font=f_h2)
        ty += 16

    scene_hormuz(draw, [c2[0] + 7, ty + 4, c2[2] - 7, ty + 82])
    by = ty + 86
    draw.text((c2[0] + 7, by), "Not verified: US says main lanes are clear.", fill=TEXT_DARK, font=f_bb)
    draw.text((c2[0] + 7, by + 13), "Sun 29 Nov · Unverified military claim.", fill=TERRACOTTA_DARK, font=f_b)
    draw.text((c2[0] + 7, y1 - 14), "Sources: Tasnim · Al Jazeera · CENTCOM", fill=TEXT_MUTED, font=get_font("sans_reg", 9))

    # --- Card 3: Kyiv ---
    draw_panel(draw, c3, fill=CREAM, outline=TERRACOTTA, width=1, radius=3)
    draw.text((c3[0] + 7, y0 + 6), "#3  Kyiv · Eastern Europe", fill=TERRACOTTA_DARK, font=get_font("sans_bold", 10))
    draw_badge(draw, c3[2] - 6, y0 + 4, "DIPLOMACY", "CONFIRMED", 9)

    lines = wrap_text(draw, "Zelensky offers a ceasefire on the current front line", f_h2, c3[2] - c3[0] - 14)
    ty = y0 + 21
    for ln in lines[:2]:
        draw.text((c3[0] + 7, ty), ln, fill=TEXT_DARK, font=f_h2)
        ty += 16

    scene_kyiv(draw, [c3[0] + 7, ty + 4, c3[2] - 7, ty + 82])
    by = ty + 86
    draw.text((c3[0] + 7, by), '"A very careful compromise," he says.', fill=TEXT_DARK, font=f_bb)
    draw.text((c3[0] + 7, by + 13), "About 08:00 UTC report.", fill=TEXT_DARK, font=f_b)
    draw.text((c3[0] + 7, y1 - 14), "Sources: Al Jazeera · Kyiv Post", fill=TEXT_MUTED, font=get_font("sans_reg", 9))


def render_grid_cards(draw: ImageDraw.ImageDraw):
    """Cards 4-13 in a 2-column x 5-row grid occupying LEFT 65% (x=8..659, y=289..719)."""
    start_x, start_y = 8, 289
    col_w = 323
    row_h = 82
    gap_x, gap_y = 5, 5

    f_meta = get_font("sans_bold", 8)
    f_head = get_font("serif_bold", 11)
    f_body = get_font("sans_reg", 9)
    f_call = get_font("sans_bold", 8)
    f_src = get_font("sans_reg", 8)

    for idx, card in enumerate(GRID_CARDS):
        row = idx // 2
        col = idx % 2
        x0 = start_x + col * (col_w + gap_x)
        y0 = start_y + row * (row_h + gap_y)
        x1 = x0 + col_w
        y1 = y0 + row_h

        draw_panel(draw, [x0, y0, x1, y1], fill=CREAM, outline=TERRACOTTA, width=1, radius=3)

        # Mini-scene on left (82x72)
        scene_box = [x0 + 5, y0 + 5, x0 + 87, y1 - 5]
        card["scene"](draw, scene_box)

        # Text block on right (x0+92 .. x1-5)
        tx = x0 + 92
        tw_max = (x1 - 5) - tx

        # Top meta (always includes city + region) + compact badge
        bx0 = draw_badge(draw, x1 - 4, y0 + 4, card["tag"], card["status"], 7)
        meta = f"#{card['num']} {card['city']} · {card['region']}"
        meta_max = bx0 - tx - 3
        mw, _ = text_size(draw, meta, f_meta)
        if mw > meta_max:
            # Shorten country suffix only if needed while keeping city + region
            city_short = card["city"].split(",")[0]
            meta = f"#{card['num']} {city_short} · {card['region']}"
        draw.text((tx, y0 + 5), meta, fill=TERRACOTTA_DARK, font=f_meta)

        # Headline (up to 2 lines, clean 12px leading)
        hlines = wrap_text(draw, card["headline"], f_head, tw_max)
        hy = y0 + 17
        for ln in hlines[:2]:
            draw.text((tx, hy), ln, fill=TEXT_DARK, font=f_head)
            hy += 12

        # Body (1-2 lines)
        blines = wrap_text(draw, card["body"], f_body, tw_max)
        by = hy + 2
        for ln in blines[:2]:
            draw.text((tx, by), ln, fill=TEXT_DARK, font=f_body)
            by += 10

        # Bottom line: callout pill + sources
        call_txt = card["callout"]
        cw, _ = text_size(draw, call_txt, f_call)
        cy = y1 - 14
        draw.rounded_rectangle([tx, cy, tx + cw + 6, cy + 11], radius=2, fill=CREAM_ALT, outline=TERRACOTTA, width=1)
        draw.text((tx + 3, cy + 1), call_txt, fill=TERRACOTTA_DARK, font=f_call)

        src_x = tx + cw + 10
        draw.text((src_x, cy + 1), card["sources"], fill=TEXT_MUTED, font=f_src)


def render_map_column(draw: ImageDraw.ImageDraw):
    """RIGHT 35% tall vertical map column (x=665..1016, y=289..719)."""
    x0, y0, x1, y1 = 665, 289, 1016, 719
    draw_panel(draw, [x0, y0, x1, y1], fill=BG_TEAL, outline=TERRACOTTA, width=2, radius=3)

    # Column header
    f_hdr = get_font("sans_bold", 11)
    draw.text((x0 + 10, y0 + 7), "GLOBAL DISPATCH MAP · 13 SCENES", fill=CREAM, font=f_hdr)

    # World map (expanded height for better balance)
    map_box = [x0 + 8, y0 + 25, x1 - 8, y0 + 248]
    draw_world_map(draw, map_box)

    # Pin list below map (exact wording)
    pin_box = [x0 + 8, y0 + 254, x1 - 8, y0 + 325]
    draw_panel(draw, pin_box, fill=CREAM, outline=TERRACOTTA, width=1, radius=3)
    draw.text((pin_box[0] + 7, pin_box[1] + 5), "LOCATIONS ON MAP", fill=TERRACOTTA_DARK, font=get_font("sans_bold", 9))

    pin_text = (
        "1 Madrid · 2 Hormuz · 3 Kyiv · 4 Inner Mongolia · 5 Bern · "
        "6 Jerusalem · 7 Kohlu · 8 West Kordofan · 9 Crete · 10 Shariatpur · "
        "11 Bologna · 12 Quito · 13 Cape Canaveral"
    )
    f_pin_list = get_font("sans_bold", 10)
    plines = wrap_text(draw, pin_text, f_pin_list, (pin_box[2] - pin_box[0]) - 14)
    py = pin_box[1] + 18
    for ln in plines:
        draw.text((pin_box[0] + 7, py), ln, fill=TEXT_DARK, font=f_pin_list)
        py += 14

    # 12 Region pills (counts total 43) — terracotta outline, terracotta text
    reg_box = [x0 + 8, y0 + 331, x1 - 8, y1 - 8]
    draw_panel(draw, reg_box, fill=CREAM, outline=TERRACOTTA, width=1, radius=3)
    draw.text((reg_box[0] + 7, reg_box[1] + 5), "12 REGIONS · 43 STORIES", fill=TERRACOTTA_DARK, font=get_font("sans_bold", 9))

    f_pill = get_font("sans_bold", 9)
    px = reg_box[0] + 7
    py = reg_box[1] + 20
    max_x = reg_box[2] - 6
    for rname, rcnt in REGIONS:
        label = f"{rname} {rcnt}"
        lw, _ = text_size(draw, label, f_pill)
        pw = lw + 10
        ph = 15
        if px + pw > max_x:
            px = reg_box[0] + 7
            py += 19
        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=7, fill=CREAM, outline=TERRACOTTA, width=1)
        draw.text((px + 5, py + 2), label, fill=TERRACOTTA_DARK, font=f_pill)
        px += pw + 5


def render_kpi_strip(draw: ImageDraw.ImageDraw):
    """Full-width KPI strip below body (y=723..767)."""
    box = [8, 723, 1016, 767]
    draw_panel(draw, box, fill=CREAM, outline=TERRACOTTA, width=1, radius=3)

    col_w = (1016 - 8) / len(KPIS)
    f_num = get_font("serif_bold", 20)
    f_lbl = get_font("sans_bold", 10)

    for i, (num, lbl) in enumerate(KPIS):
        cx = int(8 + (i + 0.5) * col_w)
        if i > 0:
            dx = int(8 + i * col_w)
            draw.line([(dx, 729), (dx, 761)], fill=TERRACOTTA, width=1)
        nw, _ = text_size(draw, num, f_num)
        lw, _ = text_size(draw, lbl, f_lbl)
        draw.text((cx - nw // 2, 726), num, fill=TERRACOTTA, font=f_num)
        draw.text((cx - lw // 2, 750), lbl, fill=TEXT_DARK, font=f_lbl)


def render_also_briefs(draw: ImageDraw.ImageDraw):
    """30 briefs (items 14-43) in 3 columns (y=771..927)."""
    box = [8, 771, 1016, 927]
    draw_panel(draw, box, fill=CREAM, outline=TERRACOTTA, width=1, radius=3)

    # Header bar inside panel
    draw.text((16, 775), "ALSO ON SUNDAY 29 NOVEMBER — 30 BRIEFS (ITEMS 14–43)", fill=TERRACOTTA_DARK, font=get_font("sans_bold", 10))
    draw.line([(16, 788), (1008, 788)], fill=TERRACOTTA, width=1)

    col_w = 328
    col_xs = [16, 348, 680]
    f_br = get_font("sans_reg", 9)
    f_br_b = get_font("sans_bold", 9)

    for idx, text in enumerate(BRIEFS):
        col = idx // 10
        row = idx % 10
        x = col_xs[col]
        y = 792 + row * 13

        # Always bold the item number + prefix before ':' for uniform typographic rhythm
        cur_x = x
        rest = text
        if ":" in text:
            pre, rest = text.split(":", 1)
            draw.text((cur_x, y), pre + ":", fill=TEXT_DARK, font=f_br_b)
            pw, _ = text_size(draw, pre + ":", f_br_b)
            cur_x += pw

        # Highlight "CLAIM" in terracotta bold if present
        if "CLAIM" in rest:
            before, after = rest.split("CLAIM", 1)
            draw.text((cur_x, y), before, fill=TEXT_DARK, font=f_br)
            bw, _ = text_size(draw, before, f_br)
            cur_x += bw
            draw.text((cur_x, y), "CLAIM", fill=TERRACOTTA, font=f_br_b)
            cw, _ = text_size(draw, "CLAIM", f_br_b)
            draw.text((cur_x + cw, y), after, fill=TEXT_DARK, font=f_br)
        else:
            draw.text((cur_x, y), rest, fill=TEXT_DARK, font=f_br)

    # Subtle column dividers
    draw.line([(342, 792), (342, 922)], fill="#D5C7AE", width=1)
    draw.line([(674, 792), (674, 922)], fill="#D5C7AE", width=1)


def render_date_check(draw: ImageDraw.ImageDraw):
    """DATE CHECK box with red #E5484D border, 2 exact lines (y=931..969)."""
    box = [8, 931, 1016, 969]
    draw_panel(draw, box, fill=CREAM, outline=RED_ALERT, width=2, radius=3)

    # Red badge on left (centered label)
    draw.rounded_rectangle([14, 937, 94, 963], radius=2, fill=RED_ALERT)
    f_badge = get_font("sans_bold", 10)
    bw, bh = text_size(draw, "DATE CHECK", f_badge)
    draw.text((14 + (80 - bw) // 2, 937 + (26 - bh) // 2 - 1), "DATE CHECK", fill=WHITE, font=f_badge)

    f_dc = get_font("sans_bold", 10)
    f_dcr = get_font("sans_reg", 10)
    l1_pre = "Not Sunday's news — Sat 28: "
    l1_rest = "Taiwan local elections · Victoria votes · Kunar blast · Myanmar air strikes · LA quake · Libertadores final · Falklands ruling."
    l2_pre = "Not yet happened — Mon 30: "
    l2_rest = "Duterte ICC trial opens."

    x = 102
    draw.text((x, 937), l1_pre, fill=RED_ALERT, font=f_dc)
    pw1, _ = text_size(draw, l1_pre, f_dc)
    draw.text((x + pw1, 937), l1_rest, fill=TEXT_DARK, font=f_dcr)

    draw.text((x, 952), l2_pre, fill=RED_ALERT, font=f_dc)
    pw2, _ = text_size(draw, l2_pre, f_dc)
    draw.text((x + pw2, 952), l2_rest, fill=TEXT_DARK, font=f_dcr)


def render_footer(draw: ImageDraw.ImageDraw):
    """Footer HOW SURE legend (y=973..1016)."""
    box = [8, 973, 1016, 1016]
    draw_panel(draw, box, fill=CREAM_ALT, outline=TERRACOTTA, width=1, radius=3)

    f_b = get_font("sans_bold", 10)
    f_r = get_font("sans_reg", 10)

    l1 = "HOW SURE:  OFFICIAL — an authority's word · CONFIRMED — 2+ outlets · REPORTED — witnesses or one outlet · CLAIM — one side, unverified."
    l2 = "Times are UTC. 'Sun 29 Nov' = hour not reported · all scenes are drawn."

    draw.text((16, 979), l1, fill=TEXT_DARK, font=f_b)
    draw.text((16, 996), l2, fill=TEXT_MUTED, font=f_r)


def main():
    img = Image.new("RGB", (W, H), BG_TEAL)
    draw = ImageDraw.Draw(img)

    render_top_header(draw)
    render_masthead(draw)
    render_utc_strip(draw)
    render_hero_row(draw)
    render_grid_cards(draw)
    render_map_column(draw)
    render_kpi_strip(draw)
    render_also_briefs(draw)
    render_date_check(draw)
    render_footer(draw)

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out_path, format="PNG", optimize=True)
    size = os.path.getsize(out_path)
    print(f"Wrote {out_path} ({W}x{H}, {size:,} bytes)")


if __name__ == "__main__":
    main()
