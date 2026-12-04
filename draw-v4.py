#!/usr/bin/env python3
"""Render the News-image 20261203 v4 front page (1024x1024, PIL).

Fresh authoring for v4 (this session). Template: News-22 v5 / News-24 v2 /
News-4 v2 winning shape — 33 stories (3 heroes + 12 cards + 18 ALSO), 7 region
tabs, stats row of 6, UTC strip, dotted world map with numbered pins, DATE CHECK.
Stories: see STORIES-V4.md. NEVER read draw-v2.py / v3 main.py for this file.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 247, 238)
INK = (32, 32, 32)
NAVY = (18, 38, 66)
NAVY_LT = (38, 62, 100)
RED = (178, 34, 34)
RED_DK = (140, 22, 22)
GREY = (110, 110, 110)
GREY_LT = (150, 150, 145)
CREAM = (240, 234, 220)
GREEN = (34, 120, 60)
ORANGE = (190, 100, 20)
MAP_BG = (228, 236, 242)
MAP_LAND = (146, 160, 176)
MAP_DOT = (96, 108, 124)

SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, font, max_w):
    """Greedy word wrap to a list of lines fitting max_w."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if font.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def trunc(text, font, max_w):
    if font.getlength(text) <= max_w:
        return text
    while text and font.getlength(text + "…") > max_w:
        text = text[:-1]
    return text + "…"


def centre(d, y, text, font, fill, x0=0, x1=W):
    w = font.getlength(text)
    d.text(((x0 + x1 - w) / 2, y), text, font=font, fill=fill)


def tag_pill(d, x, y, label, fill):
    """Small certainty tag: coloured block + white bold caps. Returns width."""
    f = F(SANS_B, 9)
    w = int(f.getlength(label)) + 10
    d.rounded_rectangle([x, y, x + w, y + 13], radius=3, fill=fill)
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


TAG_FILL = {"CONFIRMED": GREEN, "REPORTED": NAVY, "CLAIM": ORANGE,
            "FORECAST": (110, 60, 140)}


def tag_w(label):
    return int(F(SANS_B, 9).getlength(label)) + 10


# card region line is number + region only (banner already carries the topic;
# longest "11 ASIA-PACIFIC" + REPORTED fits the 156px card, per News-4 v2)
CREG = {4: "WORLD", 5: "WORLD", 6: "WORLD", 7: "WORLD", 8: "MIDDLE EAST",
        9: "EUROPE", 10: "EUROPE", 11: "ASIA-PACIFIC", 12: "WORLD",
        13: "AMERICAS", 14: "ASIA-PACIFIC", 15: "OCEANIA"}


def banner(d, x, y, w, label):
    """Red label banner ON the art (top edge)."""
    f = F(SANS_B, 10)
    bw = int(f.getlength(label)) + 12
    d.rectangle([x, y, x + min(bw, w), y + 16], fill=RED)
    d.text((x + 6, y + 3), trunc(label, f, w - 12), font=f, fill=(255, 255, 255))


def num_badge(d, x, y, n, r=13):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255),
              outline=RED, width=2)
    f = F(SANS_B, 15 if n < 10 else 13)
    t = str(n)
    d.text((x - f.getlength(t) / 2, y - 8), t, font=f, fill=RED)


# ---------------------------------------------------------------- scenes
# Each scene draws flat-vector art into (x, y, w, h). Distinct per story.

def sc_kim(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(198, 216, 232))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(120, 130, 140))
    for bx, bw, bh in [(6, 26, 52), (38, 20, 68), (64, 30, 46), (100, 22, 60),
                       (128, 26, 44), (160, 20, 58), (186, 30, 50), (216, 22, 64),
                       (244, 26, 48), (276, 20, 56), (300, 16, 42)]:
        d.rectangle([x + bx, y + h - 34 - bh, x + bx + bw, y + h - 34],
                    fill=(90, 105, 125))
    # Beijing gate: red block + yellow roof
    d.rectangle([x + 120, y + 18, x + 200, y + 62], fill=(178, 34, 34))
    d.polygon([(x + 112, y + 18), (x + 208, y + 18), (x + 196, y + 6),
               (x + 124, y + 6)], fill=(220, 170, 40))
    for wx in range(128, 196, 14):
        d.rectangle([x + wx, y + 30, x + wx + 7, y + 44], fill=(240, 210, 90))
    # red flags
    for fx in (30, 292):
        d.rectangle([x + fx, y + 8, x + fx + 2, y + 40], fill=(80, 80, 80))
        d.polygon([(x + fx + 2, y + 8), (x + fx + 18, y + 13), (x + fx + 2, y + 18)],
                  fill=(178, 34, 34))
    # armoured train across the bottom
    d.rectangle([x, y + h - 30, x + w, y + h - 8], fill=(28, 90, 60))
    d.rectangle([x, y + h - 30, x + w, y + h - 26], fill=(240, 210, 90))
    for wx in range(10, w - 14, 26):
        d.rectangle([x + wx, y + h - 22, x + wx + 14, y + h - 12],
                    fill=(200, 225, 240))
    for wx in range(16, w - 10, 34):
        d.ellipse([x + wx, y + h - 8, x + wx + 10, y + h - 2], fill=(20, 20, 20))


def sc_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 58, 96))
    d.rectangle([x, y + h - 40, x + w, y + h], fill=(28, 28, 38))
    # towers
    for bx, bw, bh in [(10, 34, 78), (52, 28, 96), (88, 36, 70), (132, 26, 88),
                       (164, 34, 64), (206, 28, 92), (242, 32, 74), (282, 24, 58)]:
        d.rectangle([x + bx, y + h - 40 - bh, x + bx + bw, y + h - 40],
                    fill=(18, 18, 28))
        for wy in range(6, bh - 8, 14):
            for wx in (6, 18):
                if (bx + wy) % 3:
                    d.rectangle([x + bx + wx, y + h - 40 - bh + wy,
                                 x + bx + wx + 5, y + h - 40 - bh + wy + 7],
                                fill=(240, 200, 90))
    # flames on two towers
    for fx, fy in [(60, y + h - 136), (220, y + h - 132)]:
        d.polygon([(fx - 14, fy + 26), (fx, fy), (fx + 14, fy + 26)],
                  fill=(230, 120, 30))
        d.polygon([(fx - 8, fy + 26), (fx, fy + 10), (fx + 8, fy + 26)],
                  fill=(250, 200, 60))
    # smoke
    for sx, sy, sr in [(66, y + 18, 16), (86, y + 8, 12), (226, y + 22, 14),
                       (244, y + 12, 10)]:
        d.ellipse([sx - sr, sy - sr // 2, sx + sr, sy + sr // 2], fill=(120, 120, 130))
    # opera dome
    d.pieslice([x + 250, y + h - 62, x + 300, y + h - 22], 180, 360,
               fill=(70, 140, 140))
    d.rectangle([x + 250, y + h - 42, x + 300, y + h - 40], fill=(240, 230, 200))


def sc_india(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(206, 226, 238))
    # parliament: sandstone block, triangular roof, columns
    d.polygon([(x + 60, y + 26), (x + 160, y + 26), (x + 260, y + 26),
               (x + 240, y + 8), (x + 80, y + 8)], fill=(150, 110, 70))
    d.rectangle([x + 60, y + 26, x + 260, y + h - 30], fill=(205, 175, 125))
    for cx in range(72, 250, 26):
        d.rectangle([x + cx, y + 34, x + cx + 12, y + h - 34], fill=(240, 230, 205))
    d.rectangle([x + 148, y + 60, x + 172, y + h - 30], fill=(90, 60, 30))
    # tricolour base
    d.rectangle([x, y + h - 30, x + w, y + h - 20], fill=(255, 153, 51))
    d.rectangle([x, y + h - 20, x + w, y + h - 10], fill=(240, 240, 240))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(19, 136, 8))
    d.ellipse([x + w // 2 - 6, y + h - 20, x + w // 2 + 6, y + h - 8],
              outline=(0, 0, 128), width=2)


def sc_europa(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 14, 30))
    for _ in range(40):
        sx = x + (_ * 37) % w
        sy = y + (_ * 53) % h
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    # Jupiter bands
    cx, cy, r = x + w - 34, y + 30, 30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(210, 180, 140))
    for by, bc in [(cy - 16, (180, 140, 100)), (cy - 5, (235, 215, 185)),
                   (cy + 6, (190, 150, 110)), (cy + 16, (220, 200, 170))]:
        d.rectangle([cx - r, by, cx + r, by + 7], fill=bc)
    d.ellipse([cx + 8, cy + 8, cx + 20, cy + 14], fill=(200, 90, 60))
    # icy moon Europa
    d.ellipse([x + 12, y + h - 34, x + 40, y + h - 6], fill=(200, 220, 235))
    d.line([x + 14, y + h - 20, x + 26, y + h - 26, x + 36, y + h - 16],
           fill=(150, 170, 190), width=1)
    # spacecraft
    d.rectangle([x + w // 2 - 4, y + h // 2 - 4, x + w // 2 + 14, y + h // 2 + 6],
                fill=(220, 220, 225))
    d.rectangle([x + w // 2 - 22, y + h // 2 - 2, x + w // 2 - 4, y + h // 2 + 4],
                fill=(90, 110, 180))
    d.rectangle([x + w // 2 + 14, y + h // 2 - 2, x + w // 2 + 32, y + h // 2 + 4],
                fill=(90, 110, 180))
    d.line([x + w // 2 + 32, y + h // 2 + 1, cx - 10, cy + 10], fill=(240, 240, 240),
           width=1)


def sc_dow(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 236, 222))
    for bx, bw, bh in [(8, 22, 40), (36, 18, 55), (60, 24, 34), (90, 18, 48),
                       (114, 22, 30), (140, 16, 44)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(70, 90, 110))
        for wy in range(6, bh - 6, 10):
            d.rectangle([x + bx + 4, y + h - bh + wy, x + bx + bw - 4,
                         y + h - bh + wy + 4], fill=(200, 220, 235))
    # rising arrow
    pts = [(x + 6, y + h - 18), (x + 44, y + h - 34), (x + 74, y + h - 26),
           (x + 108, y + h - 44), (x + 148, y + h - 52)]
    d.line(pts, fill=(34, 120, 60), width=4)
    d.polygon([(x + 148, y + h - 52), (x + 132, y + h - 50), (x + 146, y + h - 38)],
              fill=(34, 120, 60))


def sc_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 32, 54))
    # falling chart
    pts = [(x + 4, y + 10), (x + 40, y + 16), (x + 76, y + 12), (x + 112, y + 30),
           (x + 148, y + 44)]
    d.line(pts, fill=(220, 70, 60), width=3)
    # orange coin
    cx, cy, r = x + w // 2, y + h // 2 + 4, 24
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 147, 26))
    d.ellipse([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4],
              outline=(255, 255, 255), width=1)
    bf = F(SANS_B, 30)
    d.text((cx - bf.getlength("B") / 2, cy - 16), "B", font=bf, fill=(255, 255, 255))
    d.line([cx - 12, cy - 18, cx - 12, cy + 18], fill=(255, 255, 255), width=2)
    d.line([cx + 12, cy - 18, cx + 12, cy + 18], fill=(255, 255, 255), width=2)


def sc_climate(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 210))
    # sun
    sx, sy, sr = x + w - 30, y + 22, 14
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(230, 90, 40))
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        d.line([sx + int(sr * 1.4 * math.cos(a)), sy + int(sr * 1.4 * math.sin(a)),
                sx + int(sr * 1.9 * math.cos(a)), sy + int(sr * 1.9 * math.sin(a))],
               fill=(230, 90, 40), width=2)
    # globe
    d.ellipse([x + 12, y + h - 44, x + 56, y + h], fill=(90, 140, 200))
    d.ellipse([x + 20, y + h - 36, x + 34, y + h - 26], fill=(80, 160, 90))
    d.ellipse([x + 36, y + h - 18, x + 50, y + h - 8], fill=(80, 160, 90))
    # thermometer
    d.rounded_rectangle([x + 84, y + 10, x + 104, y + h - 22], radius=10,
                        fill=(255, 255, 255), outline=(120, 120, 120))
    d.rectangle([x + 91, y + 22, x + 97, y + h - 30], fill=(220, 60, 40))
    d.ellipse([x + 80, y + h - 34, x + 108, y + h - 6], fill=(220, 60, 40))
    for ty in range(20, h - 30, 12):
        d.line([x + 104, y + ty, x + 110, y + ty], fill=(120, 120, 120), width=1)


def sc_riyadh(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 25, 50))
    for _ in range(24):
        sx = x + (_ * 41) % w
        sy = y + (_ * 29) % (h // 2)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    # office tower
    d.rectangle([x + 58, y + 12, x + 104, y + h - 8], fill=(60, 70, 100))
    for wy in range(18, h - 14, 12):
        for wx in (64, 78, 92):
            d.rectangle([x + wx, y + wy, x + wx + 8, y + wy + 6],
                        fill=(240, 210, 110))
    # debris streaks
    for sx, sy, ex, ey in [(20, 8, 56, 40), (130, 4, 108, 34), (150, 18, 120, 44)]:
        d.line([x + sx, y + sy, x + ex, y + ey], fill=(250, 180, 60), width=2)
        d.ellipse([x + ex - 3, y + ey - 3, x + ex + 3, y + ey + 3],
                  fill=(250, 120, 40))
    # smoke puff at tower top
    d.ellipse([x + 66, y + 2, x + 96, y + 18], fill=(150, 150, 160))


def sc_lugano(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 215, 235))
    # mountains
    d.polygon([(x, y + 44), (x + 40, y + 6), (x + 80, y + 44)], fill=(110, 130, 110))
    d.polygon([(x + 60, y + 44), (x + 110, y + 2), (x + 160, y + 44)],
              fill=(90, 115, 95))
    d.polygon([(x + 100, y + 12), (x + 110, y + 2), (x + 120, y + 12)],
              fill=(255, 255, 255))
    # lake
    d.rectangle([x, y + 44, x + w, y + h], fill=(70, 130, 180))
    d.line([x + 8, y + 52, x + 60, y + 52, x + 100, y + 58, x + 150, y + 58],
           fill=(200, 230, 245), width=1)
    # conference hall
    d.rectangle([x + 18, y + 52, x + 86, y + h - 8], fill=(240, 235, 220))
    d.polygon([(x + 14, y + 52), (x + 90, y + 52), (x + 78, y + 42),
               (x + 26, y + 42)], fill=(160, 60, 60))
    for wx in range(26, 80, 12):
        d.rectangle([x + wx, y + 60, x + wx + 6, y + h - 14], fill=(120, 160, 200))
    # flags
    for fx, fc in [(104, (200, 40, 40)), (120, (40, 80, 180)), (136, (240, 200, 60))]:
        d.rectangle([x + fx, y + 46, x + fx + 2, y + h - 8], fill=(80, 80, 80))
        d.rectangle([x + fx + 2, y + 46, x + fx + 14, y + 54], fill=fc)


def sc_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 196))
    # tilted buildings
    d.polygon([(x + 14, y + 30), (x + 44, y + 24), (x + 48, y + h - 22),
               (x + 18, y + h - 22)], fill=(120, 120, 130))
    d.polygon([(x + 58, y + 40), (x + 92, y + 46), (x + 88, y + h - 22),
               (x + 54, y + h - 22)], fill=(95, 95, 110))
    d.polygon([(x + 104, y + 26), (x + 138, y + 32), (x + 134, y + h - 22),
               (x + 100, y + h - 22)], fill=(140, 140, 150))
    for bx, by in [(24, 40), (66, 52), (112, 38)]:
        d.rectangle([x + bx, y + by, x + bx + 8, y + by + 7], fill=(240, 210, 110))
    # ground crack
    d.line([x + 6, y + h - 22, x + 40, y + h - 30, x + 70, y + h - 20,
            x + 104, y + h - 28, x + 150, y + h - 20], fill=(60, 40, 30), width=3)
    # seismograph strip
    d.rectangle([x + 8, y + 6, x + w - 8, y + 18], fill=(255, 255, 255))
    d.line([x + 10, y + 12, x + 40, y + 12, x + 52, y + 7, x + 64, y + 16,
            x + 76, y + 8, x + 92, y + 14, x + 110, y + 12, x + 148, y + 12],
           fill=(200, 40, 40), width=1)


def sc_nepal(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 220, 235))
    d.polygon([(x, y + 40), (x + 44, y + 4), (x + 88, y + 40)], fill=(130, 140, 155))
    d.polygon([(x + 34, y + 14), (x + 44, y + 4), (x + 54, y + 14)],
              fill=(255, 255, 255))
    d.polygon([(x + 70, y + 40), (x + 120, y + 8), (x + 160, y + 40)],
              fill=(110, 125, 145))
    # flood water
    d.rectangle([x, y + 40, x + w, y + h], fill=(60, 110, 170))
    d.line([x + 6, y + 50, x + 50, y + 50, x + 90, y + 56, x + 150, y + 56],
           fill=(180, 220, 240), width=1)
    d.line([x + 6, y + 62, x + 70, y + 62, x + 120, y + 68, x + 150, y + 68],
           fill=(150, 200, 230), width=1)
    # house roofs poking out
    for hx in (18, 66, 112):
        d.polygon([(x + hx, y + 48), (x + hx + 18, y + 36), (x + hx + 36, y + 48)],
                  fill=(180, 70, 50))
    # rain
    for rx in range(10, w - 6, 18):
        d.line([x + rx, y + 4, x + rx - 3, y + 14], fill=(140, 170, 200), width=1)


def sc_elnino(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 220, 170))
    sx, sy, sr = x + w - 32, y + 20, 15
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(230, 110, 40))
    # ocean bands
    for by, bc in [(36, (240, 170, 90)), (48, (220, 120, 60)), (60, (90, 140, 190))]:
        d.rectangle([x, y + by, x + w, y + h], fill=bc)
    # warm current swirls
    for cx, cy, r in [(40, y + h - 26, 16), (86, y + h - 20, 12), (128, y + h - 28, 14)]:
        d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=(255, 255, 255),
              width=2)
    # waves
    for wx in range(6, w - 10, 22):
        d.arc([x + wx, y + h - 12, x + wx + 16, y + h - 2], 180, 360,
              fill=(255, 255, 255), width=2)


def sc_huang(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 222, 232))
    # capitol dome
    d.rectangle([x + 52, y + 34, x + 104, y + h - 12], fill=(240, 238, 230))
    d.pieslice([x + 56, y + 8, x + 100, y + 40], 180, 360, fill=(240, 238, 230))
    d.rectangle([x + 76, y + 2, x + 80, y + 10], fill=(200, 170, 90))
    for cx in range(58, 100, 12):
        d.rectangle([x + cx, y + 44, x + cx + 5, y + h - 12], fill=(200, 195, 180))
    # hearing table + chip
    d.rectangle([x + 8, y + h - 22, x + w - 8, y + h - 8], fill=(120, 80, 50))
    d.rectangle([x + 116, y + h - 34, x + 146, y + h - 4], fill=(30, 30, 40))
    for px in range(118, 146, 6):
        d.line([x + px, y + h - 38, x + px, y + h - 34], fill=(220, 180, 60), width=1)
        d.line([x + px, y + h - 4, x + px, y + h], fill=(220, 180, 60), width=1)
    d.rectangle([x + 126, y + h - 26, x + 136, y + h - 12], fill=(220, 180, 60))


def sc_japan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 205, 228))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(50, 110, 170))
    # bomber silhouette
    bx, by = x + 34, y + 22
    d.polygon([(bx, by + 6), (bx + 70, by + 2), (bx + 84, by + 6), (bx + 70, by + 10),
               (bx, by + 10)], fill=(50, 50, 60))
    d.polygon([(bx + 30, by + 6), (bx + 44, by - 6), (bx + 52, by + 6)],
              fill=(50, 50, 60))
    # jets
    for jx, jy in [(96, y + 44), (118, y + 56)]:
        d.polygon([(jx, jy), (jx + 22, jy + 5), (jx, jy + 10)], fill=(90, 100, 115))
        d.polygon([(jx + 8, jy + 5), (jx + 14, jy - 4), (jx + 18, jy + 5)],
                  fill=(90, 100, 115))
    # sun + waves
    d.ellipse([x + w - 26, y + 8, x + w - 6, y + 28], fill=(240, 120, 60))
    for wx in range(8, w - 8, 26):
        d.arc([x + wx, y + h - 14, x + wx + 18, y + h - 4], 180, 360,
              fill=(200, 230, 245), width=2)


def sc_vc(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 228, 214))
    # war memorial: stone plinth + columns
    d.rectangle([x + 30, y + h - 26, x + w - 30, y + h - 12], fill=(150, 145, 130))
    for cx in range(40, w - 44, 20):
        d.rectangle([x + cx, y + 34, x + cx + 9, y + h - 26], fill=(200, 195, 180))
    d.rectangle([x + 28, y + 26, x + w - 28, y + 34], fill=(170, 165, 150))
    # medal: gold cross + ribbon
    mx, my = x + w // 2, y + 52
    d.polygon([(mx - 7, my - 16), (mx + 7, my - 16), (mx + 4, my + 14),
               (mx - 4, my + 14)], fill=(140, 40, 60))
    d.ellipse([mx - 13, my + 10, mx + 13, my + 36], fill=(220, 175, 60),
              outline=(160, 120, 30), width=2)
    d.text((mx - 5, my + 18), "V", font=F(SERIF_B, 14), fill=(120, 80, 20))
    # gum tree
    d.rectangle([x + 8, y + 44, x + 12, y + h - 26], fill=(110, 80, 50))
    d.ellipse([x + 2, y + 28, x + 22, y + 48], fill=(90, 140, 80))
    d.ellipse([x + w - 24, y + 30, x + w - 4, y + 50], fill=(90, 140, 80))


SCENES = {"kim": sc_kim, "kyiv": sc_kyiv, "india": sc_india, "europa": sc_europa,
          "dow": sc_dow, "bitcoin": sc_bitcoin, "climate": sc_climate,
          "riyadh": sc_riyadh, "lugano": sc_lugano, "quake": sc_quake,
          "nepal": sc_nepal, "elnino": sc_elnino, "huang": sc_huang,
          "japan": sc_japan, "vc": sc_vc}


def blit_scene(img, name, x, y, w, h):
    """Draw a scene at its 320x120 design size, then scale into (x, y, w, h).
    Keeps every scene's coordinates valid at both hero (320x120) and card
    (156x56) sizes; banners/badges are drawn separately on the main image."""
    tmp = Image.new("RGB", (320, 120), PAPER)
    td = ImageDraw.Draw(tmp)
    SCENES[name](td, 0, 0, 320, 120)
    tmp = tmp.resize((w, h), Image.LANCZOS)
    img.paste(tmp, (x, y))

# ---------------------------------------------------------------- map
# Simplified continent polygons (lon, lat). Equirectangular into the strip.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-70, 62),
     (-55, 52), (-60, 45), (-75, 35), (-80, 25), (-90, 20), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 48), (-145, 60)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-70, -20), (-80, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 58), (10, 59), (18, 56),
     (21, 55), (24, 58), (30, 60), (30, 70), (25, 71), (18, 69), (12, 65),
     (5, 60), (-5, 50)],
    [(-6, 35), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12),
     (51, 10), (48, 0), (40, -10), (35, -20), (32, -28), (20, -35), (15, -27),
     (12, -18), (9, -1), (4, 6), (-8, 5), (-15, 12), (-17, 15), (-16, 20),
     (-10, 30)],
    [(30, 70), (40, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (160, 70), (178, 66), (170, 60), (162, 55), (158, 50), (142, 45),
     (140, 40), (130, 35), (127, 33), (120, 30), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (80, 15), (75, 8), (70, 20), (65, 25),
     (58, 26), (52, 28), (48, 30), (44, 30), (40, 35), (36, 36), (30, 40)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -11), (137, -12), (132, -11), (126, -14), (122, -17), (118, -20)],
]

MAP_X0, MAP_X1, MAP_Y0, MAP_Y1 = 24, 1000, 752, 804


def map_xy(lon, lat):
    lat = min(max(lat, -55), 75)  # clamp so polygons stay inside the strip
    mx = MAP_X0 + (lon + 180) / 360 * (MAP_X1 - MAP_X0)
    my = MAP_Y0 + (75 - lat) / 130 * (MAP_Y1 - MAP_Y0)
    return mx, my


def draw_map(img, d, pins):
    """Dotted world map (News-4 v2c fix, deepened for v4 map-only fix):
    land (146,160,176) + dots (96,108,124), 3px dots on a 5px grid inside
    the polygons via a mask. v4's 52px strip made the v2c values read pale,
    so land + dots were darkened and dots enlarged; pins untouched."""
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=MAP_BG)
    land_mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(land_mask)
    for poly in CONTINENTS:
        pts = [map_xy(lon, lat) for lon, lat in poly]
        md.polygon(pts, fill=255)
        d.polygon(pts, fill=MAP_LAND)
    # dotted texture: 3px dots on a 5px grid, only where land is
    dot_mask = Image.new("L", (W, H), 0)
    dd = ImageDraw.Draw(dot_mask)
    for gy in range(MAP_Y0, MAP_Y1, 5):
        for gx in range(MAP_X0, MAP_X1, 5):
            dd.ellipse([gx, gy, gx + 2, gy + 2], fill=255)
    from PIL import ImageChops
    both = ImageChops.multiply(land_mask, dot_mask)
    dots = Image.new("RGB", (W, H), MAP_DOT)
    img.paste(dots, (0, 0), both)
    # re-draw land border lightly so polygon edges stay crisp
    for poly in CONTINENTS:
        pts = [map_xy(lon, lat) for lon, lat in poly]
        d.line(pts + [pts[0]], fill=(122, 134, 148), width=1)
    # pins: red circles, white numbers
    for n, (px, py) in pins.items():
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        f = F(SANS_B, 8 if n < 10 else 7)
        t = str(n)
        d.text((px - f.getlength(t) / 2, py - 5), t, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- data
HEROES = [
    dict(n=1, scene="kim", banner="STATE VISIT, DAY THREE",
         loc="1 BEIJING, CHINA · DIPLOMACY", tag="REPORTED",
         head="Kim in Beijing for a third day of talks",
         deck="The North Korean leader is on his first state visit in 44 years. "
              "Trade, security and the border are on the table as the visit "
              "enters its third day.",
         src="(AP)"),
    dict(n=2, scene="kyiv", banner="THIRD DAY OF STRIKES",
         loc="2 KYIV, UKRAINE · WAR", tag="REPORTED",
         head="Kyiv struck for a third day as Berlin sends aid",
         deck="Eight more were killed on Thursday as strikes pounded the capital; "
              "a shopping centre was hit. Berlin will send more IRIS-T missiles.",
         src="(BBC)"),
    dict(n=3, scene="india", banner="850 SEATS, 33% FOR WOMEN",
         loc="3 NEW DELHI, INDIA · POLITICS", tag="CONFIRMED",
         head="India votes a bigger house, a third for women",
         deck="The upper house passed delimitation and quota bills 177–65, clearing "
              "the way for an 850-seat Lok Sabha. A third of seats go to women.",
         src="(Reuters)"),
]

CARDS = [
    dict(n=4, scene="europa", banner="CLOSEST JUPITER FLYBY",
         loc="4 JUPITER · SPACE", tag="REPORTED",
         head="Europa Clipper brushes Jupiter",
         deck="Past Jupiter at 3:14 p.m. ET, bound for Europa.",
         src="(NASA)"),
    dict(n=5, scene="dow", banner="SEVENTH STRAIGHT WIN",
         loc="5 NEW YORK, USA · MARKETS", tag="REPORTED",
         head="Dow wins a seventh straight day",
         deck="The Dow rose 0.6% to 48,120; the S&P set a record.",
         src="(AP)"),
    dict(n=6, scene="bitcoin", banner="BELOW $60,000",
         loc="6 NEW YORK, USA · MARKETS", tag="REPORTED",
         head="Bitcoin sinks below $60,000",
         deck="Bitcoin funds have bled for ten straight days, $4.18bn out.",
         src="(Bloomberg)"),
    dict(n=7, scene="climate", banner="HOTTEST NOVEMBER EVER",
         loc="7 READING, UK · CLIMATE", tag="CONFIRMED",
         head="November was 2°C above pre-industrial",
         deck="2.05°C above pre-industrial — the hottest November ever.",
         src="(Copernicus)"),
    dict(n=8, scene="riyadh", banner="4 HURT IN RIYADH",
         loc="8 RIYADH, SAUDI ARABIA · MIDDLE EAST", tag="REPORTED",
         head="Houthi debris falls on a Riyadh tower",
         deck="A missile was downed at 1:59 a.m.; debris hit a tower.",
         src="(SPA)"),
    dict(n=9, scene="lugano", banner="57 STATES IN LUGANO",
         loc="9 LUGANO, SWITZERLAND · EUROPE", tag="REPORTED",
         head="Europe's security ministers meet in Lugano",
         deck="57 states at the table; no final declaration expected.",
         src="(OSCE)"),
    dict(n=10, scene="quake", banner="MAGNITUDE 5.5",
         loc="10 ISTANBUL, TÜRKIYE · EUROPE", tag="REPORTED",
         head="A 5.5 earthquake rattles Istanbul",
         deck="A magnitude 5.5 earthquake rattled Istanbul on Thursday.",
         src="(AP)"),
    dict(n=11, scene="nepal", banner="TOLL AT 5,366",
         loc="11 KATHMANDU, NEPAL · ASIA", tag="CONFIRMED",
         head="Nepal's flood toll reaches 5,366",
         deck="The monsoon flood toll rose to 5,366 on Thursday.",
         src="(AP)"),
    dict(n=12, scene="elnino", banner="STRONGEST ON RECORD",
         loc="12 PACIFIC OCEAN · WORLD", tag="CONFIRMED",
         head="El Niño is now the strongest on record",
         deck="The WMO: the strongest Pacific warming ever measured.",
         src="(WMO)"),
    dict(n=13, scene="huang", banner="CHIPS WERE SMUGGLED",
         loc="13 WASHINGTON, USA · AMERICAS", tag="REPORTED",
         head="Nvidia chief grilled over smuggled chips",
         deck="Huang told senators Nvidia chips were smuggled into China.",
         src="(AP)"),
    dict(n=14, scene="japan", banner="TOKYO STAYS ALERT",
         loc="14 TOKYO, JAPAN · ASIA", tag="REPORTED",
         head="Japan stays alert as China defends patrols",
         deck="Tokyo will stay alert after Beijing cited 'provocations'.",
         src="(Reuters)"),
    dict(n=15, scene="vc", banner="SEVENTH VC",
         loc="15 CANBERRA, AUSTRALIA · OCEANIA", tag="CONFIRMED",
         head="Australia names a new Victoria Cross hero",
         deck="David Anthony Hore is only the seventh recipient.",
         src="(ABC)"),
]

ALSO_L = [
    "16 AMERICAS: Epstein bill passes (Wed) — Senate unanimous; on Trump's desk.",
    "17 EUROPE: NATO's €3bn aid gap (Wed) — €67bn of €70bn secured for Kyiv.",
    "18 AMERICAS: Brazil shrinks 0.4% (Wed) — first contraction since 2021.",
    "19 AFRICA: Kenya starts pumping oil (Wed) — Turkana crude, 20,000 bpd.",
    "20 EUROPE: Liverpool 2–1 Sunderland — Barcola's 95th-minute winner.",
    "21 AMERICAS: Shutdown countdown — funding runs out 11 Dec; talks stalled.",
    "22 AMERICAS: Lutnick refuses to testify — declines Senate Banking hearing.",
    "23 AMERICAS: Jeffries backs stock-trade ban — backs banning Congress trades.",
    "24 EUROPE: Denmark–French nuclear pact — Denmark signs nuclear energy pact.",
]
ALSO_R = [
    "25 EUROPE: Cyprus joins Schengen — Cyprus joins the Schengen zone.",
    "26 AMERICAS: FBI disrupts New York plot — FBI says it disrupted a plot.",
    "27 AFRICA: Hakimi named African Player of the Year — takes the CAF award.",
    "28 ASIA-PACIFIC: Accenture–Jio $480m AI deal — a $480m AI deal signed.",
    "29 ASIA-PACIFIC: Rupee slides to 92.97 — slides amid RBI decision nerves.",
    "30 MIDDLE EAST: IRGC seizes three tankers (claim) — three tankers in the Gulf.",
    "31 MIDDLE EAST: LNG carrier hit near Hormuz — hit near the Strait of Hormuz.",
    "32 MIDDLE EAST: Saudi–Qatar defence pact — Saudi Arabia and Qatar sign pact.",
    "33 MIDDLE EAST: Eisenkot launches coalition — ex-IDF chief launches coalition.",
]

STATS = [("33", "STORIES ON THIS PAGE"), ("7", "REGIONS"),
         ("850", "SEATS IN INDIA'S NEW HOUSE"),
         ("5,366", "NEPAL FLOOD DEATH TOLL"), ("48,120", "DOW'S RECORD CLOSE"),
         ("2.05°C", "NOVEMBER ABOVE PRE-INDUSTRIAL")]

TABS = [("EUROPE", 7, (30, 80, 160)), ("MIDDLE EAST", 5, (178, 120, 30)),
        ("AMERICAS", 7, (178, 34, 34)), ("ASIA-PACIFIC", 6, (34, 120, 60)),
        ("AFRICA", 2, (200, 140, 20)), ("OCEANIA", 1, (0, 130, 140)),
        ("WORLD", 5, (90, 90, 110))]

UTC_SLOTS = ["05:30  Kyiv toll reaches 25",
             "06:31  Houthi debris in Riyadh",
             "09:00  OSCE opens in Lugano",
             "20:14  Europa Clipper flyby",
             "21:00  Dow record 48,120",
             "PRESS 22:00 UTC"]

PINS = {1: (828, 766), 2: (600, 758), 3: (721, 771), 5: (314, 763),
        8: (639, 772), 9: (542, 766), 10: (586, 770), 11: (743, 771),
        13: (298, 771), 14: (891, 768), 15: (916, 796), 17: (520, 762),
        18: (382, 788), 19: (612, 783), 20: (500, 759)}

DATE_CHECK = ("Buffett died Tue 1 Dec · Schumer kept his leadership Tue 1 Dec, 38–12 over "
              "Van Hollen · Caine died Mon 1 Dec · Estonia shut its Russia border Mon 1 Dec · "
              "UAE quit the Sudan peace group Tue 2 Dec · Gukesh's Game 7 drawn Tue 2 Dec · "
              "The UN's $2.8bn hunger appeal — Tue 2 Dec · Aleutians 7.5 (30 Nov) · "
              "Mexico 6.8 (30 Nov) · Myanmar bus, 24 dead (29 Nov).")
LEGEND = ("CERTAINTY: REPORTED = carried by the day's wires · CLAIM = one side's account, "
          "labelled as such · FORECAST = still to happen when drawn · CONFIRMED = official "
          "or 2+ outlets.")
SOURCES = ("Sources: AP · Reuters · BBC · Bloomberg · SPA · OSCE · NASA · Copernicus · "
           "WMO · USGS · ABC · CAF.   Pictures and map: original, drawn in code.   "
           "Wires read to press time 22:00 UTC.")

# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # top band
    d.rectangle([0, 0, W, 24], fill=NAVY)
    f_band = F(SANS_B, 11)
    d.text((24, 6), "THE WORLD IN ONE DAY", font=f_band, fill=CREAM)
    rt = "33 STORIES · 7 REGIONS · EVERY ONE DATED THURSDAY 3 DECEMBER 2026"
    d.text((W - 24 - f_band.getlength(rt), 6), rt, font=f_band, fill=CREAM)

    # masthead + standfirst
    f_mast = F(SERIF_B, 60)
    centre(d, 32, "Thursday 3 December 2026", f_mast, INK)
    f_stand = F(SERIF_I, 15)
    centre(d, 98, "Kim in Beijing as Kyiv burns for a third day · India votes a bigger "
                  "house · A spacecraft brushes Jupiter", f_stand, RED)

    # stats row of 6
    f_num = F(SERIF_B, 26)
    f_cap = F(SANS, 9)
    cell_w = 976 // 6
    for i, (num, cap) in enumerate(STATS):
        cx0 = 24 + i * cell_w
        d.rectangle([cx0 + 2, 118, cx0 + cell_w - 2, 170], outline=GREY_LT, width=1)
        centre(d, 120, num, f_num, RED, cx0, cx0 + cell_w)
        for j, ln in enumerate(wrap(cap, f_cap, cell_w - 12)):
            centre(d, 148 + j * 10, ln, f_cap, GREY, cx0, cx0 + cell_w)

    # region tabs
    f_tab = F(SANS_B, 11)
    tx = 24
    for name, cnt, col in TABS:
        label = f"{name} {cnt}"
        tw = int(f_tab.getlength(label)) + 16
        d.rounded_rectangle([tx, 174, tx + tw, 194], radius=4, fill=col)
        d.text((tx + 8, 178), label, font=f_tab, fill=(255, 255, 255))
        tx += tw + 6

    # UTC strip
    d.rectangle([0, 198, W, 226], fill=NAVY)
    f_utc = F(SANS, 11)
    slot_w = 976 // 6
    for i, slot in enumerate(UTC_SLOTS):
        d.text((24 + i * slot_w + 4, 207),
               trunc(slot, f_utc, slot_w - 10), font=f_utc, fill=CREAM)

    # heroes: 3 columns x 320 wide, y 230-474
    f_hloc = F(SANS_B, 10)
    f_hhead = F(SERIF_B, 28)
    f_hdeck = F(SERIF, 12)
    f_hsrc = F(SANS, 9)
    for i, hro in enumerate(HEROES):
        hx = 24 + i * 328
        hw = 320
        blit_scene(img, hro["scene"], hx, 230, hw, 120)
        banner(d, hx, 230, hw, hro["banner"])
        num_badge(d, hx + 16, 230 + 120 - 16, hro["n"])
        # location line + tag (tag right-aligned by measured width)
        d.text((hx, 354), hro["loc"], font=f_hloc, fill=INK)
        tag_pill(d, hx + hw - tag_w(hro["tag"]), 354, hro["tag"],
                 TAG_FILL[hro["tag"]])
        # headline, 2 lines
        for j, ln in enumerate(wrap(hro["head"], f_hhead, hw)[:2]):
            d.text((hx, 368 + j * 28), ln, font=f_hhead, fill=INK)
        # deck, 3 lines
        for j, ln in enumerate(wrap(hro["deck"], f_hdeck, hw)[:3]):
            d.text((hx, 426 + j * 12), ln, font=f_hdeck, fill=(60, 60, 60))
        d.text((hx, 464), hro["src"], font=f_hsrc, fill=GREY)

    # cards: 2 rows x 6, 156 wide, 126 tall
    f_cloc = F(SANS_B, 8)
    f_chead = F(SERIF_B, 14)
    f_cdeck = F(SERIF, 10)
    f_csrc = F(SANS, 7)
    for i, cd in enumerate(CARDS):
        row, col = divmod(i, 6)
        cx = 24 + col * 164
        cy = 478 + row * 128
        cw = 156
        blit_scene(img, cd["scene"], cx, cy, cw, 56)
        banner(d, cx, cy, cw, cd["banner"])
        d.text((cx, cy + 60), f"{cd['n']} {CREG[cd['n']]}", font=f_cloc, fill=INK)
        tag_pill(d, cx + cw - tag_w(cd["tag"]), cy + 60, cd["tag"],
                 TAG_FILL[cd["tag"]])
        for j, ln in enumerate(wrap(cd["head"], f_chead, cw)[:2]):
            d.text((cx, cy + 72 + j * 14), ln, font=f_chead, fill=INK)
        for j, ln in enumerate(wrap(cd["deck"], f_cdeck, cw)[:2]):
            d.text((cx, cy + 100 + j * 10), ln, font=f_cdeck, fill=(60, 60, 60))
        d.text((cx, cy + 121), cd["src"], font=f_csrc, fill=GREY)

    # map title + strip (cards end 734)
    f_mapt = F(SANS_B, 13)
    f_mapn = F(SANS, 10)
    d.text((24, 738), "WHERE IT HAPPENED", font=f_mapt, fill=INK)
    d.text((24 + f_mapt.getlength("WHERE IT HAPPENED") + 8, 740),
           "— pins match story numbers", font=f_mapn, fill=GREY)
    draw_map(img, d, PINS)

    # ALSO: title + 18 items, 2 columns x 9 rows
    f_at = F(SANS_B, 13)
    d.text((24, 810), "ALSO ON THURSDAY 3 DECEMBER", font=f_at, fill=RED)
    d.text((24 + f_at.getlength("ALSO ON THURSDAY 3 DECEMBER") + 8, 812),
           "— 18 MORE STORIES", font=F(SANS_B, 11), fill=INK)
    f_also = F(SANS, 11)
    for j, ln in enumerate(ALSO_L):
        d.text((24, 830 + j * 11), trunc(ln, f_also, 476), font=f_also, fill=INK)
    for j, ln in enumerate(ALSO_R):
        d.text((524, 830 + j * 11), trunc(ln, f_also, 476), font=f_also, fill=INK)

    # DATE CHECK: red-bordered box
    d.rectangle([24, 936, 1000, 988], outline=RED, width=2)
    f_dct = F(SANS_B, 11)
    d.text((32, 941), "DATE CHECK — LEFT OUT AS OTHER DAYS' NEWS:", font=f_dct,
           fill=RED)
    f_dc = F(SANS, 10)
    for j, ln in enumerate(wrap(DATE_CHECK, f_dc, 960)[:2]):
        d.text((32, 955 + j * 11), ln, font=f_dc, fill=INK)
    f_leg = F(SANS, 9)
    d.text((32, 977), trunc(LEGEND, f_leg, 960), font=f_leg, fill=GREY)

    # sources footer
    f_src = F(SANS, 8)
    d.text((24, 993), trunc(SOURCES, f_src, 976), font=f_src, fill=GREY)

    # bottom navy band
    d.rectangle([0, 1006, W, 1024], fill=NAVY)
    d.text((24, 1011), "THE WORLD IN ONE DAY", font=f_band, fill=CREAM)
    rb = "THURSDAY 3 DECEMBER 2026 · ONE PAGE"
    d.text((W - 24 - f_band.getlength(rb), 1011), rb, font=f_band, fill=CREAM)

    return img


if __name__ == "__main__":
    import hashlib
    import os
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    im = render()
    im.save(out)
    data = open(out, "rb").read()
    print(f"wrote {out}: {im.size} {len(data)} bytes "
          f"sha256 {hashlib.sha256(data).hexdigest()}")
    small = im.resize((400, 400), Image.LANCZOS)
    small.save(out.replace("entry.png", "entry-400.png"))
    print("wrote 400px check image")
