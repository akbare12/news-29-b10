"""Render entry.png for news-image-20261129 (Sunday 29 November 2026).

Build-time only (Pillow). Deterministic: no randomness, no clock, no network.
Output: 1024x1024 PNG, < 1 MiB. Run: python3 draw.py  (writes entry.png next
to this file, and a 300px preview to preview-300.png for the crop check).
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

NAVY = (20, 38, 74)
NAVY_DARK = (13, 26, 50)
NAVY_MID = (27, 42, 74)
CREAM = (247, 241, 227)
CREAM_DIM = (214, 205, 182)
PAPER = (255, 255, 255)
INK = (31, 41, 55)
GREY = (107, 114, 128)
LIGHT_GREY = (229, 231, 235)
RED = (185, 28, 28)
RED_BRITE = (220, 38, 38)
TEAL = (14, 122, 95)
AMBER = (180, 83, 9)
BLUE = (29, 78, 216)
GREEN = (22, 163, 74)
GOLD = (217, 119, 6)
SKY = (207, 227, 242)
MAP_BG = (220, 232, 240)
LAND = (227, 213, 179)
LAND_EDGE = (184, 166, 126)

_FONT_CACHE = {}


def font(name, size):
    key = (name, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    base = "/usr/share/fonts/truetype/dejavu/"
    cands = {
        "sans": ["DejaVuSans.ttf"],
        "sans-bold": ["DejaVuSans-Bold.ttf"],
        "sans-oblique": ["DejaVuSans-Oblique.ttf", "DejaVuSans.ttf"],
        "serif": ["DejaVuSerif.ttf"],
        "serif-bold": ["DejaVuSerif-Bold.ttf"],
        "serif-italic": ["DejaVuSerif-Italic.ttf", "DejaVuSerif.ttf"],
    }[name]
    f = None
    for c in cands:
        p = base + c
        if os.path.exists(p):
            try:
                f = ImageFont.truetype(p, size)
                break
            except Exception:
                continue
    if f is None:
        f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def tw(draw, text, f):
    return draw.textlength(text, font=f)


def wrap(draw, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if tw(draw, t, f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, f, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def pill(draw, x, y, text, f, bg, fg, pad_x=6, pad_y=2):
    w = int(tw(draw, text, f)) + 2 * pad_x
    h = f.size + 2 * pad_y + 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    draw.text((x + pad_x, y + pad_y), text, font=f, fill=fg)
    return w


BADGE_FILL = {"OFFICIAL": NAVY, "CONFIRMED": TEAL, "REPORTED": AMBER, "CLAIM": RED}


def badge(draw, x, y, label, f):
    return pill(draw, x, y, label, f, BADGE_FILL[label], PAPER, pad_x=7, pad_y=2)


# ---------------------------------------------------------------- scenes
def scene_sky(d, x0, y0, x1, y1, top, bot):
    d.rectangle([x0, y0, x1, y1], fill=bot)
    d.rectangle([x0, y0, x1, y0 + (y1 - y0) * 2 // 3], fill=top)


def sun(d, cx, cy, r, col=(250, 204, 21)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def scene_parliament(d, x0, y0, x1, y1):
    """Hero scene: parliament building above a seat hemicycle."""
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=PAPER)
    d.rectangle([x0, y0, x1, y0 + int(h * 0.58)], fill=SKY)
    sun(d, x0 + w - 26, y0 + 22, 11)
    # ground
    d.rectangle([x0, y0 + int(h * 0.58), x1, y1], fill=(232, 228, 216))
    # parliament building
    bx0, bx1 = x0 + 18, x1 - 18
    by1 = y0 + int(h * 0.58)
    by0 = by1 - int(h * 0.34)
    d.rectangle([bx0, by0 + 16, bx1, by1], fill=(238, 230, 210))
    d.polygon([(bx0 - 4, by0 + 18), (x0 + w // 2, by0 - 8), (bx1 + 4, by0 + 18)],
              fill=(214, 196, 160))
    d.ellipse([x0 + w // 2 - 16, by0 - 22, x0 + w // 2 + 16, by0 + 8],
              fill=(196, 176, 138))
    for i in range(6):
        cx = bx0 + 14 + i * ((bx1 - bx0 - 28) // 5)
        d.rectangle([cx, by0 + 22, cx + 7, by1 - 6], fill=(196, 176, 138))
    d.rectangle([bx0 - 6, by1 - 6, bx1 + 6, by1], fill=(180, 160, 120))
    # Spanish flag on the roof
    d.line([x0 + w // 2, by0 - 22, x0 + w // 2, by0 - 36], fill=(90, 90, 90), width=2)
    d.rectangle([x0 + w // 2, by0 - 36, x0 + w // 2 + 22, by0 - 26], fill=RED_BRITE)
    d.rectangle([x0 + w // 2, by0 - 30, x0 + w // 2 + 22, by0 - 26], fill=(250, 204, 21))
    # seat hemicycle (donut arcs, party shares of 350)
    cx, cy = x0 + w // 2, y1 - 6
    r_out, r_in = 50, 36
    shares = [(BLUE, 132), ((30, 58, 138), 2), (GREEN, 52), ((156, 163, 175), 48),
              (RED_BRITE, 116)]
    total = 350.0
    ang = 180.0
    for col, n in shares:
        span = 180.0 * n / total
        d.arc([cx - r_out, cy - r_out, cx + r_out, cy + r_out],
              start=ang - span, end=ang, fill=col, width=14)
        ang -= span
    d.text((cx - 12, cy - 30), "186", font=font("sans-bold", 18), fill=NAVY)


def scene_tanker(d, x0, y0, x1, y1):
    scene_sky(d, x0, y0, x1, y1, (252, 211, 77), (30, 90, 140))
    d.rectangle([x0, y0 + (y1 - y0) * 3 // 5, x1, y1], fill=(23, 68, 110))
    for i, tx in enumerate((0.08, 0.42, 0.72)):
        hx = x0 + int((x1 - x0) * tx)
        hy = y0 + 19
        d.rectangle([hx, hy, hx + 52, hy + 10], fill=(20, 20, 20))
        d.rectangle([hx + 38, hy - 8, hx + 48, hy], fill=(20, 20, 20))
        d.rectangle([hx + 6, hy + 10, hx + 46, hy + 13], fill=(120, 20, 20))
    for mx, my in ((0.30, 0.72), (0.62, 0.80)):
        cx, cy = x0 + int((x1 - x0) * mx), y0 + int((y1 - y0) * my)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(10, 10, 10))


def scene_kyiv(d, x0, y0, x1, y1):
    scene_sky(d, x0, y0, x1, y1, (180, 210, 235), (240, 235, 220))
    # skyline
    base = y0 + (y1 - y0) * 3 // 5
    for bx, bw, bh in ((0.04, 0.16, 0.30), (0.24, 0.12, 0.42), (0.40, 0.18, 0.26),
                       (0.62, 0.14, 0.36), (0.80, 0.15, 0.28)):
        d.rectangle([x0 + int((x1 - x0) * bx), base - int((y1 - y0) * bh),
                     x0 + int((x1 - x0) * (bx + bw)), base], fill=(90, 100, 120))
    d.rectangle([x0, base, x1, y1], fill=(150, 160, 130))
    # dove
    cx, cy = x0 + int((x1 - x0) * 0.45), y0 + int((y1 - y0) * 0.30)
    d.ellipse([cx - 16, cy - 6, cx + 10, cy + 6], fill=PAPER)
    d.ellipse([cx + 6, cy - 8, cx + 16, cy + 2], fill=PAPER)
    d.polygon([(cx - 16, cy - 2), (cx - 30, cy - 10), (cx - 28, cy + 4)], fill=PAPER)
    d.line([cx + 2, cy + 8, cx + 14, cy + 16], fill=(34, 139, 34), width=2)


def scene_shenzhou(d, x0, y0, x1, y1):
    scene_sky(d, x0, y0, x1, y1, (24, 42, 84), (196, 164, 120))
    for sx, sy in ((0.12, 0.15), (0.30, 0.28), (0.05, 0.40)):
        d.ellipse([x0 + int((x1 - x0) * sx) - 1, y0 + int((y1 - y0) * sy) - 1,
                   x0 + int((x1 - x0) * sx) + 1, y0 + int((y1 - y0) * sy) + 1],
                  fill=PAPER)
    cx = x0 + (x1 - x0) // 2
    cy = y0 + 10
    d.pieslice([cx - 24, y0 + 1, cx + 24, y0 + 19], start=180, end=360,
               fill=(220, 38, 38))
    d.line([cx - 18, y0 + 10, cx - 7, y0 + 24], fill=PAPER, width=2)
    d.line([cx + 18, y0 + 10, cx + 7, y0 + 24], fill=PAPER, width=2)
    d.rounded_rectangle([cx - 9, y0 + 24, cx + 9, y0 + 31], radius=3,
                        fill=(240, 120, 40))
    d.rectangle([cx - 9, y0 + 27, cx + 9, y0 + 29], fill=PAPER)


def scene_swiss(d, x0, y0, x1, y1):
    scene_sky(d, x0, y0, x1, y1, (170, 205, 235), (120, 160, 110))
    for tx, th in ((0.05, 0.45), (0.35, 0.60), (0.68, 0.50)):
        px = x0 + int((x1 - x0) * tx)
        pw = int((x1 - x0) * 0.30)
        py = y0 + (y1 - y0) * 0.62
        d.polygon([(px, py - int((y1 - y0) * th)), (px + pw, py),
                   (px + pw // 2, py - int((y1 - y0) * th * 0.45))],
                  fill=(240, 244, 248))
        d.polygon([(px, py - int((y1 - y0) * th)), (px + pw // 2, py),
                   (px + pw, py)], fill=(210, 220, 230))
    d.rectangle([x0, y0 + (y1 - y0) * 0.62, x1, y1], fill=(90, 130, 80))
    # Swiss cross flag (left, clear of the top-right callout pill)
    fx, fy = x0 + int((x1 - x0) * 0.08), y0 + 4
    d.rectangle([fx, fy, fx + 26, fy + 26], fill=RED_BRITE)
    d.rectangle([fx + 11, fy + 4, fx + 15, fy + 22], fill=PAPER)
    d.rectangle([fx + 4, fy + 11, fx + 22, fy + 15], fill=PAPER)
    # ballot box
    bx, by = x0 + int((x1 - x0) * 0.52), y0 + 18
    d.rectangle([bx, by, bx + 34, by + 14], fill=(250, 250, 250),
                outline=NAVY, width=2)
    d.rectangle([bx + 8, by - 6, bx + 26, by], fill=(250, 250, 250),
                outline=NAVY, width=2)


def scene_jerusalem(d, x0, y0, x1, y1):
    scene_sky(d, x0, y0, x1, y1, (250, 210, 140), (210, 180, 140))
    sun(d, x0 + int((x1 - x0) * 0.12), y0 + 7, 8)
    base = y0 + 23
    d.rectangle([x0, base, x1, y1], fill=(190, 160, 115))
    cx = x0 + (x1 - x0) // 2
    d.rectangle([cx - 46, base - 22, cx + 46, base], fill=(150, 130, 95))
    d.pieslice([cx - 20, base - 16, cx + 20, base + 2], start=180, end=360,
               fill=(217, 164, 32))
    d.rectangle([cx - 2, base - 20, cx + 2, base - 16], fill=(217, 164, 32))
    d.rectangle([x0 + int((x1 - x0) * 0.06), base - 14,
                 x0 + int((x1 - x0) * 0.24), base], fill=(170, 145, 105))
    d.rectangle([x0 + int((x1 - x0) * 0.76), base - 18,
                 x0 + int((x1 - x0) * 0.94), base], fill=(170, 145, 105))


def scene_kohlu(d, x0, y0, x1, y1):
    scene_sky(d, x0, y0, x1, y1, (235, 220, 190), (150, 110, 70))
    for tx, th in ((0.0, 0.5), (0.35, 0.65), (0.65, 0.45)):
        px = x0 + int((x1 - x0) * tx)
        pw = int((x1 - x0) * 0.38)
        py = y0 + (y1 - y0) * 0.66
        d.polygon([(px, py), (px + pw // 2, py - int((y1 - y0) * th)),
                   (px + pw, py)], fill=(120, 90, 60))
    d.rectangle([x0, y0 + (y1 - y0) * 0.66, x1, y1], fill=(90, 65, 40))
    for tx in (0.10, 0.55):
        tx0 = x0 + int((x1 - x0) * tx)
        ty = y0 + 19
        d.rectangle([tx0, ty, tx0 + 34, ty + 10], fill=(200, 60, 40))
        d.rectangle([tx0 + 34, ty + 3, tx0 + 46, ty + 10], fill=(180, 50, 35))
        d.ellipse([tx0 + 6, ty + 10, tx0 + 12, ty + 14], fill=(20, 20, 20))
        d.ellipse([tx0 + 32, ty + 10, tx0 + 38, ty + 14], fill=(20, 20, 20))
    d.pieslice([x0 + int((x1 - x0) * 0.82), y0 + 22,
                x0 + int((x1 - x0) * 0.82) + 20, y0 + 32],
               start=180, end=360, fill=(15, 15, 15))


def scene_sudan(d, x0, y0, x1, y1):
    scene_sky(d, x0, y0, x1, y1, (250, 220, 170), (200, 165, 110))
    sun(d, x0 + int((x1 - x0) * 0.10), y0 + 6, 8)
    d.rectangle([x0, y0 + (y1 - y0) * 0.62, x1, y1], fill=(190, 150, 95))
    # drone
    cx, cy = x0 + int((x1 - x0) * 0.55), y0 + int((y1 - y0) * 0.30)
    d.ellipse([cx - 8, cy - 3, cx + 8, cy + 3], fill=(40, 40, 40))
    for dx in (-16, 16):
        d.ellipse([cx + dx - 5, cy - 5, cx + dx + 5, cy + 2], fill=(90, 90, 90))
        d.line([cx - 8 if dx < 0 else cx + 8, cy, cx + dx, cy - 2],
               fill=(40, 40, 40), width=2)
    # car + low building
    d.rectangle([x0 + int((x1 - x0) * 0.10), y0 + 21,
                 x0 + int((x1 - x0) * 0.10) + 40, y0 + 31],
                fill=(150, 40, 40))
    d.rectangle([x0 + int((x1 - x0) * 0.68), y0 + 18,
                 x0 + int((x1 - x0) * 0.68) + 44, y0 + 33],
                fill=(160, 130, 90))


def scene_crete(d, x0, y0, x1, y1):
    scene_sky(d, x0, y0, x1, y1, (170, 210, 235), (60, 130, 180))
    d.rectangle([x0, y0 + 15, x1, y1], fill=(40, 110, 165))
    for wx in (0.15, 0.5, 0.8):
        d.arc([x0 + int((x1 - x0) * wx), y0 + 21,
               x0 + int((x1 - x0) * wx) + 26, y0 + 29],
              start=0, end=180, fill=(200, 225, 240), width=2)
    bx = x0 + int((x1 - x0) * 0.30)
    by = y0 + 12
    d.polygon([(bx, by + 8), (bx + 70, by + 8), (bx + 60, by + 16),
               (bx + 10, by + 16)], fill=(240, 240, 240))
    d.rectangle([bx + 30, by - 4, bx + 36, by + 8], fill=(240, 240, 240))
    for px in (0.38, 0.46, 0.54, 0.62):
        d.ellipse([x0 + int((x1 - x0) * px) - 2, by + 2,
                   x0 + int((x1 - x0) * px) + 2, by + 6], fill=(20, 60, 100))
    sun(d, x0 + int((x1 - x0) * 0.10), y0 + 6, 8)


def scene_bangladesh(d, x0, y0, x1, y1):
    scene_sky(d, x0, y0, x1, y1, (200, 200, 200), (120, 120, 120))
    d.rectangle([x0, y0 + (y1 - y0) * 0.62, x1, y1], fill=(90, 90, 95))
    for bx, bw in ((0.05, 0.25), (0.38, 0.22), (0.68, 0.26)):
        d.rectangle([x0 + int((x1 - x0) * bx), y0 + (y1 - y0) * 0.34,
                     x0 + int((x1 - x0) * (bx + bw)), y0 + (y1 - y0) * 0.62],
                    fill=(140, 135, 125))
    # crowd dots
    for i, cx in enumerate((0.12, 0.22, 0.32, 0.48, 0.58, 0.72, 0.84)):
        col = (200, 40, 40) if i % 3 == 0 else (30, 30, 30)
        d.ellipse([x0 + int((x1 - x0) * cx) - 3, y0 + (y1 - y0) * 0.66,
                   x0 + int((x1 - x0) * cx) + 3, y0 + (y1 - y0) * 0.66 + 6],
                  fill=col)
    # barricade stripes
    bx, by = x0 + int((x1 - x0) * 0.40), y0 + 26
    for i in range(6):
        d.rectangle([bx + i * 8, by, bx + i * 8 + 8, by + 6],
                    fill=(250, 204, 21) if i % 2 == 0 else (20, 20, 20))


def scene_bologna(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(60, 140, 90))
    d.rectangle([x0 + 8, y0 + 6, x1 - 8, y1 - 6], fill=(40, 110, 180),
                outline=PAPER, width=2)
    d.line([x0 + (x1 - x0) // 2, y0 + 6, x0 + (x1 - x0) // 2, y1 - 6],
           fill=PAPER, width=2)
    d.line([x0 + 8, y0 + (y1 - y0) // 2, x1 - 8, y0 + (y1 - y0) // 2],
           fill=PAPER, width=2)
    # trophy
    cx, cy = x0 + int((x1 - x0) * 0.32), y0 + int((y1 - y0) * 0.50)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 6], fill=(250, 204, 21))
    d.rectangle([cx - 3, cy + 6, cx + 3, cy + 14], fill=(250, 204, 21))
    d.rectangle([cx - 9, cy + 14, cx + 9, cy + 18], fill=(250, 204, 21))
    # Italian flag stripes
    fx, fy = x0 + int((x1 - x0) * 0.10), y0 + int((y1 - y0) * 0.14)
    for i, col in enumerate((GREEN, PAPER, RED_BRITE)):
        d.rectangle([fx + i * 9, fy, fx + i * 9 + 9, fy + 12], fill=col)


def scene_quito(d, x0, y0, x1, y1):
    scene_sky(d, x0, y0, x1, y1, (170, 205, 235), (110, 150, 90))
    sun(d, x0 + int((x1 - x0) * 0.08), y0 + 6, 8)
    for tx, th in ((0.0, 0.55), (0.30, 0.66), (0.60, 0.50)):
        px = x0 + int((x1 - x0) * tx)
        pw = int((x1 - x0) * 0.42)
        py = y0 + (y1 - y0) * 0.68
        d.polygon([(px, py), (px + pw // 2, py - int((y1 - y0) * th)),
                   (px + pw, py)], fill=(80, 110, 60))
        d.polygon([(px + pw // 2 - 8, py - int((y1 - y0) * th) + 8),
                   (px + pw // 2 + 8, py - int((y1 - y0) * th) + 8),
                   (px + pw // 2, py - int((y1 - y0) * th))], fill=PAPER)
    d.rectangle([x0, y0 + (y1 - y0) * 0.68, x1, y1], fill=(70, 100, 55))
    bx, by = x0 + int((x1 - x0) * 0.44), y0 + 19
    d.rectangle([bx, by, bx + 30, by + 13], fill=(250, 250, 250),
                outline=NAVY, width=2)
    d.line([bx + 6, by + 6, bx + 12, by + 10], fill=GREEN, width=3)
    d.line([bx + 12, by + 10, bx + 24, by + 3], fill=GREEN, width=3)


def scene_cygnus(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(16, 28, 56))
    for sx, sy in ((0.10, 0.15), (0.25, 0.30), (0.70, 0.25),
                   (0.92, 0.35), (0.05, 0.45)):
        d.ellipse([x0 + int((x1 - x0) * sx) - 1, y0 + int((y1 - y0) * sy) - 1,
                   x0 + int((x1 - x0) * sx) + 1, y0 + int((y1 - y0) * sy) + 1],
                  fill=PAPER)
    cx = x0 + (x1 - x0) // 2
    by = y0 + 24
    d.rectangle([cx - 8, y0 + 2, cx + 8, by], fill=(240, 240, 240))
    d.polygon([(cx - 8, y0 + 2), (cx + 8, y0 + 2),
               (cx, y0 - 0)], fill=RED_BRITE)
    d.polygon([(cx - 14, by - 4), (cx - 8, by - 12), (cx - 8, by)], fill=(200, 200, 200))
    d.polygon([(cx + 14, by - 4), (cx + 8, by - 12), (cx + 8, by)], fill=(200, 200, 200))
    d.polygon([(cx - 7, by), (cx + 7, by), (cx, by + 8)], fill=(250, 140, 30))
    d.ellipse([cx - 10, by + 6, cx + 10, by + 9], fill=(250, 204, 21))


SCENES = {
    "parliament": scene_parliament, "tanker": scene_tanker, "kyiv": scene_kyiv,
    "shenzhou": scene_shenzhou, "swiss": scene_swiss, "jerusalem": scene_jerusalem,
    "kohlu": scene_kohlu, "sudan": scene_sudan, "crete": scene_crete,
    "bangladesh": scene_bangladesh, "bologna": scene_bologna, "quito": scene_quito,
    "cygnus": scene_cygnus,
}

# ---------------------------------------------------------------- data
HERO = {
    "n": 1, "place": "MADRID", "region": "EUROPE", "topic": "ELECTION",
    "badge": "OFFICIAL",
    "headline": "Spain's right wins 186 of 350 seats; Sánchez concedes",
    "seats": [("PP", 132, BLUE), ("UPN", 2, (30, 58, 138)), ("Vox", 52, GREEN),
              ("Others", 48, (156, 163, 175)), ("PSOE", 116, RED_BRITE)],
    "line": "PP + ally UPN + Vox = 186 of 350 seats, a majority is 176.",
    "why": "WHY IT MATTERS  Ends Sánchez's 8 years in power; Congress meets "
           "23 Dec. 19:00 UTC polls close.",
    "source": "Interior Ministry · RTÉ · CNN · France 24",
    "caption": "Turnout over 79% — highest since 1982",
}

CARDS = [
    {"n": 2, "place": "STRAIT OF HORMUZ", "region": "MIDDLE EAST", "topic": "CONFLICT",
     "badge": "CLAIM", "scene": "tanker", "callout": "3 TANKERS, IRAN SAYS",
     "headline": "Iran's Guards say 3 tankers hit mines in Hormuz",
     "detail": "Not verified: US says main lanes are clear. Sun 29 Nov.",
     "source": "Tasnim · Al Jazeera · CENTCOM"},
    {"n": 3, "place": "KYIV", "region": "EASTERN EUROPE", "topic": "DIPLOMACY",
     "badge": "CONFIRMED", "scene": "kyiv", "callout": "CEASEFIRE OFFER",
     "headline": "Zelensky offers a ceasefire on the current front line",
     "detail": "\u201cA very careful compromise,\u201d he says. About 08:00 UTC report.",
     "source": "Al Jazeera · Kyiv Post"},
    {"n": 4, "place": "INNER MONGOLIA", "region": "ASIA-PACIFIC", "topic": "SPACE",
     "badge": "OFFICIAL", "scene": "shenzhou", "callout": "LANDED 21:21 UTC",
     "headline": "Shenzhou-23 lands with Pakistan's first astronaut",
     "detail": "189 days in orbit for two of the three crew. 21:21 UTC landing.",
     "source": "Xinhua · CMSA · RTHK"},
    {"n": 5, "place": "BERN", "region": "EUROPE", "topic": "REFERENDUM",
     "badge": "OFFICIAL", "scene": "swiss", "callout": "54.3% YES",
     "headline": "Swiss voters ease limits on arms exports",
     "detail": "54.3% yes in the national referendum. 11:00 UTC polls close.",
     "source": "swissinfo · AFP"},
    {"n": 6, "place": "JERUSALEM", "region": "MIDDLE EAST", "topic": "SECURITY",
     "badge": "OFFICIAL", "scene": "jerusalem", "callout": "PILOT APPROVED",
     "headline": "Israel backs pilot deployment of Gaza stabilisation force",
     "detail": "Its task: disarm Hamas. Ben-Gvir votes no. Sun 29 Nov.",
     "source": "France 24 · CNBC · Arab News"},
    {"n": 7, "place": "KOHLU, PAKISTAN", "region": "SOUTH ASIA", "topic": "ATTACK",
     "badge": "CONFIRMED", "scene": "kohlu", "callout": "11 MINERS KILLED",
     "headline": "Gunmen kill 11 coal miners in Balochistan",
     "detail": "11 dead, taken from two trucks, police say. Sun 29 Nov.",
     "source": "Reuters · Dawn · Arab News"},
    {"n": 8, "place": "WEST KORDOFAN, SUDAN", "region": "AFRICA", "topic": "CONFLICT",
     "badge": "REPORTED", "scene": "sudan", "callout": "14 KILLED",
     "headline": "Drone strikes kill 14 civilians in Sudan",
     "detail": "14 dead: 8 in a car, 6 in a restaurant. Sun 29 Nov.",
     "source": "AFP · Sudan Tribune"},
    {"n": 9, "place": "CRETE, GREECE", "region": "EUROPE", "topic": "MIGRATION",
     "badge": "OFFICIAL", "scene": "crete", "callout": "2,027 ARRIVALS",
     "headline": "Crete sees 2,027 migrant arrivals in one day",
     "detail": "2,027 in 24 h, most this year, minister says. Sun 29 Nov.",
     "source": "Kathimerini · AA · Greek Herald"},
    {"n": 10, "place": "SHARIATPUR, BANGLADESH", "region": "SOUTH ASIA", "topic": "UNREST",
     "badge": "CONFIRMED", "scene": "bangladesh", "callout": "2 KILLED",
     "headline": "Lockdown clashes kill 2 in Bangladesh",
     "detail": "2 dead as Awami League lockdown begins. Sun 29 Nov.",
     "source": "Dhaka Tribune · TBS · ANI"},
    {"n": 11, "place": "BOLOGNA, ITALY", "region": "EUROPE", "topic": "SPORT",
     "badge": "OFFICIAL", "scene": "bologna", "callout": "ITALY 2-1 SPAIN",
     "headline": "Italy beat Spain to win a 4th straight Davis Cup",
     "detail": "Italy 2-1 Spain, their 4th title in a row. About 22:00 UTC title won.",
     "source": "ITF · Tennis Majors"},
    {"n": 12, "place": "QUITO, ECUADOR", "region": "LATIN AMERICA", "topic": "ELECTION",
     "badge": "CONFIRMED", "scene": "quito", "callout": "PARTIAL COUNT",
     "headline": "Ecuador votes early for mayors; Quito mayor Muñoz leads",
     "detail": "39.9% for Muñoz; 79% of tallies counted. 22:00 UTC polls close.",
     "source": "Primicias · Vistazo · Extra"},
    {"n": 13, "place": "CAPE CANAVERAL, USA", "region": "NORTH AMERICA", "topic": "SPACE",
     "badge": "OFFICIAL", "scene": "cygnus", "callout": "LAUNCHED 15:47 UTC",
     "headline": "SpaceX launches Cygnus XL cargo ship to the ISS",
     "detail": "About 11,000 lb of cargo; due at ISS 1 Dec. 15:47 UTC launch.",
     "source": "NASA · SpaceX · Space.com"},
]

ALSO = [
    (14, "Kyiv: 101 of 140 Russian drones downed", "Air Force"),
    (15, "Ukraine: Russian strikes kill at least 3", "AP"),
    (16, "Moscow: says it downed 1,017 drones — CLAIM", "MoD"),
    (17, "Russia: drones hit a rubber factory", "Kyiv Independent"),
    (18, "Albania: second day of street clashes", "Euronews"),
    (19, "Moldova: Gagauzia elects a governor", "Moldova 1"),
    (20, "Vatican: Pope Leo XIV opens Advent", "Vatican News"),
    (21, "Football: Arsenal 2-2 Man City", "Premier League"),
    (22, "Rugby: France beat South Africa 40-34", "AP"),
    (23, "MotoGP: Fernandez wins in Valencia", "MotoGP"),
    (24, "Chess: Sindarov leads Gukesh 3-2 in Geneva", "FIDE"),
    (25, "Israel: Netanyahu-Eisenkot talks fail", "Reuters"),
    (26, "Riyadh: says it downed 3 missiles — CLAIM", "Coalition"),
    (27, "Pakistan: to send troops to Saudi Arabia", "AP"),
    (28, "Gulf: US says it hit Iran mine boat — CLAIM", "CENTCOM"),
    (29, "Iran: says US drone hit a fishing boat — CLAIM", "Xinhua"),
    (30, "Jordan: church attack toll rises to 10", "Petra"),
    (31, "OPEC+: puts off 2027 quotas until June", "OPEC"),
    (32, "Formula 1: Antonelli wins Qatar Grand Prix", "F1"),
    (33, "Kazakhstan: council elections, 58.6% turnout", "CEC"),
    (34, "Libya: recalls its ambassador to Ukraine", "AA"),
    (35, "Algeria: FLN leads local election results", "ANIE"),
    (36, "DR Congo: Ebola deaths pass 6,000", "AFP"),
    (37, "Karachi: building collapse toll rises to 16", "Dawn"),
    (38, "India: highway crash kills 13 pilgrims", "Police"),
    (39, "Seoul: Kim-Xi summit not confirmed", "Korea Times"),
    (40, "China: rocket puts 4 satellites in orbit", "Xinhua"),
    (41, "Cricket: NZ lead India by 243 runs", "Cricinfo"),
    (42, "United States: storms delay over 5,000 flights", "AP"),
    (43, "Skiing: Shiffrin's 100th slalom podium", "AP"),
]

REGION_PILLS = [
    ("Europe", 11), ("Middle East", 9), ("Eastern Europe", 5), ("South Asia", 4),
    ("Africa", 4), ("North America", 3), ("East Asia", 2), ("Asia-Pacific", 1),
    ("Latin America", 1), ("Central Asia", 1), ("Global", 1), ("Oceania", 1),
]

KPI = [
    ("186", "seats won by Spain's right — PP + UPN + Vox"),
    ("79%", "turnout in Spain, highest since 1982"),
    ("3", "tankers Iran says hit mines in Hormuz"),
    ("2,027", "migrant arrivals in Crete in a single day"),
    ("54.3%", "yes vote as Swiss ease arms-export limits"),
    ("189", "days in orbit for Shenzhou-23 crew"),
]

UTC_STRIP = [
    ("08:00", "Zelensky ceasefire offer"),
    ("11:00", "Swiss polls shut"),
    ("15:47", "Cygnus launch"),
    ("19:00", "Spain polls shut"),
    ("21:21", "Shenzhou lands"),
    ("22:00", "Italy win Davis Cup / Ecuador polls shut"),
]

# lon/lat of the 13 card places, plus pin nudge in px
PINS = [
    (1, "Madrid", -3.7, 40.4, 0, 0),
    (2, "Hormuz", 56.5, 27.0, 8, -6),
    (3, "Kyiv", 30.5, 50.4, 2, -4),
    (4, "Inner Mongolia", 112.0, 42.0, 0, -6),
    (5, "Bern", 7.4, 46.9, -8, -8),
    (6, "Jerusalem", 35.2, 31.8, -6, 8),
    (7, "Kohlu", 69.4, 29.9, 8, 2),
    (8, "West Kordofan", 28.0, 12.5, 0, 6),
    (9, "Crete", 25.2, 35.2, -12, 2),
    (10, "Shariatpur", 90.4, 23.2, 6, 4),
    (11, "Bologna", 11.3, 44.5, 12, 4),
    (12, "Quito", -78.5, -0.2, 0, 0),
    (13, "Cape Canaveral", -80.5, 28.4, 0, -4),
]

NA = [(-168, 66), (-145, 70), (-125, 71), (-110, 73), (-95, 80), (-85, 76),
      (-80, 73), (-65, 62), (-60, 55), (-55, 47), (-65, 44), (-70, 42),
      (-75, 36), (-81, 25), (-84, 30), (-90, 21), (-97, 16), (-92, 15),
      (-86, 13), (-83, 9), (-90, 14), (-97, 16), (-105, 20), (-110, 23),
      (-114, 28), (-120, 34), (-124, 40), (-124, 48), (-130, 55),
      (-140, 60), (-155, 58), (-162, 55), (-168, 66)]
SA = [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
      (-35, -8), (-37, -13), (-40, -20), (-48, -27), (-52, -33), (-58, -38),
      (-65, -41), (-68, -50), (-70, -54), (-73, -44), (-73, -37), (-71, -30),
      (-77, -22), (-80, -15), (-81, -6), (-80, 1), (-79, 9)]
EU = [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (3, 43), (7, 44), (10, 44),
      (12, 45), (16, 44), (19, 42), (21, 40), (23, 37), (26, 40), (28, 41),
      (30, 36), (27, 36), (23, 36), (20, 39), (18, 40), (14, 42), (12, 44),
      (8, 44), (3, 43), (0, 44), (-2, 48), (-4, 48), (-1, 50), (2, 51),
      (5, 53), (8, 55), (8, 57), (11, 58), (13, 56), (18, 56), (21, 55),
      (24, 58), (26, 59), (24, 61), (21, 64), (18, 69), (16, 70), (21, 70),
      (25, 71), (28, 71), (30, 70), (25, 68), (20, 66), (15, 63), (12, 60),
      (5, 60), (5, 58), (0, 57), (-3, 58), (-6, 57), (-8, 55), (-10, 54),
      (-10, 52), (-8, 51), (-6, 50), (-9, 48), (-10, 44), (-9, 37)]
AF = [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (25, 32), (30, 31),
      (33, 28), (35, 28), (37, 23), (39, 21), (43, 12), (48, 11), (51, 12),
      (48, 4), (44, -2), (40, -8), (40, -15), (36, -18), (33, -25), (28, -32),
      (20, -35), (17, -32), (15, -27), (13, -20), (12, -17), (12, -10),
      (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8), (-16, 12),
      (-17, 15), (-16, 20), (-15, 25), (-13, 28), (-10, 31), (-6, 35)]
AS = [(30, 36), (36, 36), (42, 38), (48, 40), (54, 38), (58, 37), (61, 34),
      (61, 28), (58, 26), (55, 26), (52, 27), (50, 29), (48, 29), (52, 26),
      (57, 25), (61, 25), (66, 25), (70, 22), (73, 20), (76, 15), (77, 8),
      (80, 10), (80, 16), (85, 20), (89, 22), (92, 21), (95, 16), (98, 12),
      (100, 8), (103, 2), (105, 8), (108, 12), (110, 20), (114, 22),
      (118, 25), (120, 30), (122, 35), (122, 40), (127, 40), (129, 35),
      (132, 34), (135, 35), (138, 38), (141, 42), (142, 46), (141, 52),
      (142, 58), (146, 59), (152, 59), (158, 57), (162, 56), (162, 60),
      (166, 66), (172, 66), (178, 65), (170, 62), (162, 58), (156, 55),
      (152, 50), (148, 48), (142, 44), (140, 38), (135, 34), (130, 33),
      (127, 35), (126, 38), (122, 38), (120, 34), (114, 30), (108, 24),
      (102, 18), (96, 14), (92, 16), (88, 20), (84, 18), (80, 14), (76, 10),
      (72, 14), (68, 18), (64, 22), (60, 25), (56, 26), (52, 28), (48, 30),
      (44, 29), (40, 30), (36, 31), (32, 32), (30, 36)]
AU = [(113, -22), (114, -30), (115, -34), (118, -35), (124, -33), (129, -32),
      (132, -32), (135, -35), (137, -35), (140, -38), (145, -38), (150, -37),
      (153, -32), (153, -27), (151, -24), (148, -20), (146, -19), (143, -15),
      (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14),
      (122, -17), (118, -20), (114, -22), (113, -22)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (1, 53), (1, 51),
      (-3, 50), (-5, 50)]
JP = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
      (141, 41), (142, 44), (144, 44), (143, 42), (141, 39), (139, 36),
      (136, 34), (133, 33), (130, 31)]
NZ = [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
      (175, -41), (172, -43), (169, -46), (167, -45)]
CONTINENTS = [NA, SA, EU, AF, AS, AU, UK, JP, NZ]


def draw_card(d, c, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=(200, 200, 200))
    sh = 34
    SCENES[c["scene"]](d, x + 1, y + 1, x + w - 1, y + sh)
    # number badge
    cx, cy = x + 13, y + 13
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=NAVY,
              outline=PAPER, width=2)
    f_num = font("sans-bold", 11)
    num = str(c["n"])
    d.text((cx - tw(d, num, f_num) / 2, cy - 7), num, font=f_num, fill=PAPER)
    # callout badge top-right
    f_co = font("sans-bold", 8)
    bw = pill(d, x + w - int(tw(d, c["callout"], f_co)) - 14, y + 5,
              c["callout"], f_co, NAVY_DARK, PAPER, pad_x=6, pad_y=1)
    # kicker
    f_k = font("sans-bold", 8)
    kicker = "%s · %s · %s" % (c["place"], c["region"], c["topic"])
    while tw(d, kicker, f_k) > w - 8 and len(kicker) > 10:
        kicker = kicker[:-1]
    d.text((x + 4, y + sh + 4), kicker, font=f_k, fill=RED)
    # headline
    f_h = font("sans-bold", 12)
    hl = wrap(d, c["headline"], f_h, w - 8)
    draw_lines(d, x + 4, y + sh + 16, hl[:2], f_h, INK, 14)
    # detail
    f_dt = font("sans", 9)
    dt = wrap(d, c["detail"], f_dt, w - 8)
    draw_lines(d, x + 4, y + sh + 16 + 28, dt[:2], f_dt, INK, 11)
    # source
    f_s = font("sans", 8)
    d.text((x + 4, y + h - 11), c["source"], font=f_s, fill=GREY)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 8
    y = 0
    # ---- utility bar
    d.rectangle([0, y, W, y + 20], fill=NAVY)
    f_u = font("sans-bold", 10)
    d.text((M, y + 4), "THE WORLD IN ONE DAY", font=f_u, fill=PAPER)
    right = "43 STORIES · 12 REGIONS · 13 DRAWN SCENES"
    d.text((W - M - tw(d, right, f_u), y + 4), right, font=f_u, fill=(250, 204, 21))
    y += 20
    # ---- masthead (navy dark)
    d.rectangle([0, y, W, y + 80], fill=NAVY_DARK)
    f_t = font("serif-bold", 44)
    title = "Sunday 29 November 2026"
    d.text(((W - tw(d, title, f_t)) / 2, y + 6), title, font=f_t, fill=PAPER)
    f_deck = font("serif-italic", 15)
    deck = ("Spain swings right, Iran claims 3 tankers hit Hormuz mines, "
            "Zelensky offers a front-line ceasefire")
    d.text(((W - tw(d, deck, f_deck)) / 2, y + 54), deck, font=f_deck,
           fill=CREAM_DIM)
    y += 80
    # ---- UTC strip
    d.rectangle([0, y, W, y + 17], fill=CREAM)
    f_utc = font("sans", 10)
    f_utcb = font("sans-bold", 10)
    x = M
    d.text((x, y + 3), "SUNDAY IN UTC", font=f_utcb, fill=NAVY)
    x += tw(d, "SUNDAY IN UTC", f_utcb) + 10
    for t, lbl in UTC_STRIP:
        d.text((x, y + 3), t, font=f_utcb, fill=RED)
        x += tw(d, t, f_utcb) + 3
        d.text((x, y + 3), lbl, font=f_utc, fill=INK)
        x += tw(d, lbl, f_utc) + 12
    y += 17
    # ---- region pills
    d.rectangle([0, y, W, y + 16], fill=PAPER)
    f_p = font("sans", 9)
    f_pb = font("sans-bold", 9)
    pills = []
    total_w = 0
    for name, n in REGION_PILLS:
        wtxt = int(tw(d, name + " ", f_p) + tw(d, str(n), f_pb)) + 12
        pills.append((name, n, wtxt))
        total_w += wtxt + 4
    x = (W - total_w) // 2
    for name, n, wtxt in pills:
        d.rounded_rectangle([x, y + 2, x + wtxt, y + 14], radius=6,
                            outline=(180, 180, 180), fill=(245, 245, 240))
        d.text((x + 6, y + 3), name + " ", font=f_p, fill=INK)
        d.text((x + 6 + tw(d, name + " ", f_p), y + 3), str(n), font=f_pb,
               fill=NAVY)
        x += wtxt + 4
    y += 16
    # ---- hero row: Spain (55%) + KPI sidebar (45%)
    hero_y, hero_h = y, 188
    hero_w = 568
    side_x = M + hero_w + 4
    side_w = W - M - side_x
    # hero card
    d.rectangle([M, hero_y, M + hero_w, hero_y + hero_h], fill=PAPER,
                outline=(200, 200, 200))
    sc_w = 224
    SCENES["parliament"](d, M + 1, hero_y + 1, M + sc_w, hero_y + hero_h - 22)
    f_cap = font("sans-bold", 9)
    cap = HERO["caption"]
    d.rectangle([M + 1, hero_y + hero_h - 22, M + sc_w, hero_y + hero_h - 1],
                fill=NAVY_DARK)
    d.text((M + 6, hero_y + hero_h - 17), cap, font=f_cap, fill=PAPER)
    tx = M + sc_w + 10
    twd = M + hero_w - 8 - tx
    f_k = font("sans-bold", 9)
    d.text((tx, hero_y + 6), "MADRID · EUROPE · ELECTION", font=f_k, fill=RED)
    badge(d, tx + twd - 62, hero_y + 4, "OFFICIAL", font("sans-bold", 8))
    f_h = font("sans-bold", 21)
    hl = wrap(d, HERO["headline"], f_h, twd)
    draw_lines(d, tx, hero_y + 24, hl[:3], f_h, INK, 24)
    # seat bar
    bar_y = hero_y + 24 + 3 * 24 + 4
    bx = tx
    bw = twd
    for name, n, col in HERO["seats"]:
        seg = max(2, int(bw * n / 350.0))
        d.rectangle([bx, bar_y, bx + seg, bar_y + 14], fill=col)
        bx += seg
    d.rectangle([tx, bar_y, tx + bw, bar_y + 14], outline=(100, 100, 100))
    f_leg = font("sans", 9)
    leg = "PP 132 · UPN 2 · Vox 52 · Others 48 · PSOE 116"
    d.text((tx, bar_y + 17), leg, font=f_leg, fill=INK)
    f_ln = font("sans", 10)
    ln = wrap(d, HERO["line"], f_ln, twd)
    draw_lines(d, tx, bar_y + 32, ln, f_ln, INK, 12)
    f_why = font("sans", 10)
    why = wrap(d, HERO["why"], f_why, twd)
    draw_lines(d, tx, bar_y + 32 + 12 + 4, why, f_why, INK, 12)
    f_s = font("sans", 8)
    d.text((tx, hero_y + hero_h - 12), HERO["source"], font=f_s, fill=GREY)
    # KPI sidebar
    d.rectangle([side_x, hero_y, side_x + side_w, hero_y + hero_h], fill=NAVY)
    f_kh = font("sans-bold", 11)
    d.text((side_x + 12, hero_y + 6), "THE DAY IN NUMBERS", font=f_kh,
           fill=(250, 204, 21))
    d.line([side_x + 12, hero_y + 22, side_x + side_w - 12, hero_y + 22],
           fill=(90, 110, 150), width=1)
    row_h = (hero_h - 26) // 6
    f_num = font("sans-bold", 24)
    f_lab = font("sans", 10)
    for i, (num, lab) in enumerate(KPI):
        ry = hero_y + 26 + i * row_h
        if i:
            d.line([side_x + 12, ry, side_x + side_w - 12, ry],
                   fill=(60, 80, 120), width=1)
        nw = tw(d, num, f_num)
        d.text((side_x + 108 - nw, ry + 2), num, font=f_num, fill=PAPER)
        lab_lines = wrap(d, lab, f_lab, side_w - 128)
        draw_lines(d, side_x + 118, ry + 4, lab_lines[:2], f_lab, CREAM_DIM, 12)
    y += hero_h + 4
    # ---- cards 2-13: 3 rows x 4 cols
    cw = (W - 2 * M - 3 * 6) // 4
    ch = 108
    for r in range(3):
        for cidx in range(4):
            card = CARDS[r * 4 + cidx]
            cx = M + cidx * (cw + 6)
            cy = y + r * (ch + 5)
            draw_card(d, card, cx, cy, cw, ch)
    y += 3 * ch + 2 * 5 + 4
    # ---- map full width
    map_y, map_h = y, 134
    d.rectangle([M, map_y, W - M, map_y + map_h], fill=MAP_BG,
                outline=(180, 190, 200))
    f_mt = font("sans-bold", 11)
    d.text((M + 6, map_y + 3), "WHERE IT HAPPENED", font=f_mt, fill=NAVY)
    f_ms = font("sans", 10)
    d.text((M + 6 + tw(d, "WHERE IT HAPPENED", f_mt) + 8, map_y + 4),
           "pins = picture numbers", font=f_ms, fill=GREY)
    mx0, my0 = M + 1, map_y + 17
    mw, mh = W - 2 * M - 2, 94

    def ll(lon, lat):
        return (mx0 + (lon + 170.0) / 360.0 * mw,
                my0 + (78.0 - lat) / 133.0 * mh)

    for poly in CONTINENTS:
        pts = [ll(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    f_pin = font("sans-bold", 9)
    for n, name, lon, lat, dx, dy in PINS:
        px, py = ll(lon, lat)
        qx, qy = px + dx, py + dy
        if dx or dy:
            d.line([px, py, qx, qy], fill=(90, 90, 90), width=1)
        d.ellipse([qx - 9, qy - 9, qx + 9, qy + 9], fill=NAVY, outline=PAPER,
                  width=2)
        s = str(n)
        d.text((qx - tw(d, s, f_pin) / 2, qy - 7), s, font=f_pin, fill=PAPER)
    f_leg2 = font("sans", 9)
    leg1 = "1 Madrid · 2 Hormuz · 3 Kyiv · 4 Inner Mongolia · 5 Bern · " \
           "6 Jerusalem · 7 Kohlu · 8 West Kordofan"
    leg2 = "9 Crete · 10 Shariatpur · 11 Bologna · 12 Quito · " \
           "13 Cape Canaveral"
    d.text((M + 6, map_y + map_h - 23), leg1, font=f_leg2, fill=INK)
    d.text((M + 6, map_y + map_h - 12), leg2, font=f_leg2, fill=INK)
    y += map_h + 3
    # ---- ALSO list
    f_ah = font("sans-bold", 11)
    d.text((M, y), "ALSO ON SUNDAY 29 NOVEMBER", font=f_ah, fill=NAVY)
    f_as = font("sans", 10)
    d.text((M + tw(d, "ALSO ON SUNDAY 29 NOVEMBER", f_ah) + 8, y + 1),
           "30 more stories, each with its source", font=f_as, fill=GREY)
    y += 15
    f_an = font("sans-bold", 9)
    f_at = font("sans", 9)
    col_w = (W - 2 * M - 16) // 2
    for i, (n, text, src) in enumerate(ALSO):
        col = i // 15
        row = i % 15
        ax = M + col * (col_w + 16)
        ay = y + row * 11
        d.text((ax, ay), str(n), font=f_an, fill=NAVY)
        d.text((ax + 20, ay), text, font=f_at, fill=INK)
        sw = tw(d, text, f_at)
        d.text((ax + 20 + sw + 3, ay), "(" + src + ")", font=f_at, fill=GREY)
    y += 15 * 11 + 3
    # ---- DATE CHECK
    d.rectangle([M, y, W - M, y + 28], fill=PAPER, outline=RED_BRITE, width=2)
    f_dc = font("sans-bold", 9)
    f_dt2 = font("sans", 10)
    pill(d, M + 5, y + 4, "DATE CHECK", f_dc, RED_BRITE, PAPER, pad_x=6, pad_y=1)
    dc_x = M + 5 + int(tw(d, "DATE CHECK", f_dc)) + 18
    d.text((dc_x, y + 3),
           "Not Sunday's news — Sat 28: Taiwan local elections · Victoria "
           "votes · Kunar blast · Myanmar air strikes · LA quake · "
           "Libertadores final · Falklands ruling.",
           font=f_dt2, fill=INK)
    d.text((dc_x, y + 15), "Not yet happened — Mon 30: Duterte ICC trial opens.",
           font=f_dt2, fill=INK)
    y += 28 + 2
    # ---- footer HOW SURE
    f_f = font("sans", 9)
    f_fb = font("sans-bold", 9)
    parts = [("HOW SURE  ", f_fb, NAVY),
             ("OFFICIAL", f_fb, NAVY), (" — an authority's word  ·  ", f_f, INK),
             ("CONFIRMED", f_fb, TEAL), (" — 2+ outlets  ·  ", f_f, INK),
             ("REPORTED", f_fb, AMBER), (" — witnesses or one outlet  ·  ", f_f, INK),
             ("CLAIM", f_fb, RED), (" — one side, unverified.   ", f_f, INK),
             ("Times are UTC. All scenes are drawn.", f_f, GREY)]
    tot = sum(tw(d, t, f) for t, f, _ in parts)
    fx = (W - tot) / 2
    for t, f, col in parts:
        d.text((fx, y + 2), t, font=f, fill=col)
        fx += tw(d, t, f)
    img.save(os.path.join(HERE, "entry.png"), format="PNG")
    img.resize((300, 300), Image.LANCZOS).save(
        os.path.join(HERE, "preview-300.png"), format="PNG")
    print("rendered entry.png", img.size)


if __name__ == "__main__":
    render()
