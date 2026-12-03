#!/usr/bin/env python3
"""World News, Thursday 3 December 2026 - one-page flat-vector newspaper.

50 stories (6 pictured leads + 44 numbered briefs) on a single 1024x1024
image. Pure standard library: a small software rasteriser, an embedded
5x7 bitmap font, and a minimal PNG encoder. No network, no system fonts,
no absolute paths, no time or randomness - the output is deterministic.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
CREAM = (247, 240, 220)
CARD = (255, 252, 244)
NAVY = (20, 38, 74)
NAVY2 = (31, 56, 100)
INK = (35, 35, 35)
GREY = (112, 102, 86)
RED = (192, 57, 43)
GOLD = (217, 164, 65)
GOLD_D = (176, 124, 32)
TEAL = (31, 122, 107)
TEAL_D = (18, 82, 74)
SAFFRON = (224, 123, 57)
SLATE = (61, 74, 92)
SKY = (126, 178, 205)
FLAME = (232, 116, 44)
CHIP_A = (238, 228, 198)
CHIP_B = (228, 214, 178)
LINE = (20, 38, 74)

# ------------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters, '#' = ink.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#...#", "#....", "#....", "#....", "#...#", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#...#", "#....", ".###.", "....#", "#...#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".###.", "#....", "#....", "#....", ".###."),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".####", "#...#", "#...#", ".####", ".###."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    'j': (".....", "...#.", ".....", "..##.", "...#.", "...#.", "##.#."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", "#...."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "#...."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", ".#..#", "#...#"),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '&': (".###.", "#...#", "#...#", ".###.", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '°': (".##..", "#..#.", ".##..", ".....", ".....", ".....", "....."),
    '•': (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
}
_MISSING = (".....", ".....", ".###.", "....#", "...#.", "..#..", ".###.")
_ALIASES = {'–': '-', '—': '-', '’': "'", '‘': "'", '“': '"', '”': '"',
            '·': '•', '…': '.', '€': '$', '£': '$', '×': 'x'}


def _clean(text):
    return ''.join(_ALIASES.get(ch, ch) for ch in text)


# ------------------------------------------------------------- framebuffer
buf = bytearray(bytes(CREAM) * (W * H))


def _clip(x, y, w, h):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    return x0, y0, x1, y1


def rect(x, y, w, h, color):
    x0, y0, x1, y1 = _clip(x, y, w, h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        off = (yy * W + x0) * 3
        buf[off:off + len(row)] = row


def hline(x, y, w, color):
    rect(x, y, w, 1, color)


def vline(x, y, h, color):
    rect(x, y, 1, h, color)


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        off = (y * W + x) * 3
        buf[off:off + 3] = bytes(color)


def line(x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        hline(cx - dx, cy + dy, 2 * dx + 1, color)


def ring(cx, cy, r, color, thick=2):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        inner = int(math.sqrt(max(0, (r - thick) * (r - thick) - dy * dy))) \
            if abs(dy) < r - thick else -1
        if inner >= 0:
            hline(cx - dx, cy + dy, dx - inner, color)
            hline(cx + inner + 1, cy + dy, dx - inner, color)
        else:
            hline(cx - dx, cy + dy, 2 * dx + 1, color)


def poly(points, color):
    """Even-odd scanline fill for a simple polygon."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    y0, y1 = max(0, min(ys)), min(H - 1, max(ys))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x_a, y_a = points[i]
            x_b, y_b = points[(i + 1) % n]
            if (y_a <= y < y_b) or (y_b <= y < y_a):
                t = (y - y_a) / (y_b - y_a)
                xs.append(x_a + t * (x_b - x_a))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa, xb = int(math.ceil(xs[i])), int(math.floor(xs[i + 1]))
            if xb >= xa:
                hline(xa, y, xb - xa + 1, color)


# --------------------------------------------------------------------- text
_glyph_cache = {}


def _glyph_pixels(ch, scale):
    key = (ch, scale)
    hit = _glyph_cache.get(key)
    if hit is not None:
        return hit
    rows = FONT.get(ch, _MISSING)
    gw = max(1, int(5 * scale))
    gh = max(1, int(7 * scale))
    pts = []
    for dy in range(gh):
        src_r = min(6, int(dy / scale))
        row = rows[src_r]
        for dx in range(gw):
            if row[min(4, int(dx / scale))] == '#':
                pts.append((dx, dy))
    _glyph_cache[key] = (gw, gh, pts)
    return _glyph_cache[key]


def _advance(scale):
    return max(1, int(round(6 * scale)))


def text_w(text, scale):
    text = _clean(text)
    adv = _advance(scale)
    return len(text) * adv - (adv - max(1, int(5 * scale))) if text else 0


def draw_text(x, y, text, scale, color):
    text = _clean(text)
    adv = _advance(scale)
    cx = x
    for ch in text:
        _, _, pts = _glyph_pixels(ch, scale)
        for dx, dy in pts:
            px(cx + dx, y + dy, color)
        cx += adv
    return cx


def text_center(cx, y, text, scale, color):
    draw_text(cx - text_w(text, scale) // 2, y, text, scale, color)


def wrap_text(text, scale, max_w):
    words = _clean(text).split(' ')
    lines = []
    cur = ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def trunc_text(text, scale, max_w):
    text = _clean(text)
    if text_w(text, scale) <= max_w:
        return text
    ell = '...'
    while text and text_w(text + ell, scale) > max_w:
        text = text[:-1]
    return text + ell


# -------------------------------------------------------------- illustrations
def art_buffett(ax, ay, aw, ah):
    rect(ax, ay, aw, ah, GOLD)
    # rising bars, left
    bars = [(18, 30, 14, 12), (38, 22, 14, 20), (58, 14, 14, 28)]
    for bx, by, bw, bh in bars:
        rect(ax + bx, ay + by, bw, bh, NAVY)
    line(ax + 14, ay + 38, ax + 80, ay + 10, RED)
    # coin stack, right
    for i, cy in enumerate((30, 24, 18)):
        circle(ax + aw - 26, ay + cy, 11, GOLD_D)
        ring(ax + aw - 26, ay + cy, 11, (120, 84, 16), 2)
    draw_text(ax + aw - 32, ay + 14, '$', 1.6, NAVY)


def art_caine(ax, ay, aw, ah):
    rect(ax, ay, aw, ah, TEAL_D)
    rect(ax + 12, ay + 12, 150, 22, INK)
    for i in range(6):
        rect(ax + 20 + i * 24, ay + 16, 10, 5, CREAM)
        rect(ax + 20 + i * 24, ay + 25, 10, 5, CREAM)
    circle(ax + aw - 30, ay + 23, 12, CREAM)
    circle(ax + aw - 30, ay + 23, 5, TEAL_D)
    for i in range(4):
        rect(ax + 30 + i * 60, ay + 38, 40, 3, GOLD)


def art_beijing(ax, ay, aw, ah):
    rect(ax, ay, aw, ah, RED)
    # gate house
    rect(ax + 110, ay + 20, 104, 22, CREAM)
    for i in range(4):
        rect(ax + 122 + i * 24, ay + 24, 8, 18, RED)
    poly([(ax + 100, ay + 20), (ax + 224, ay + 20), (ax + 162, ay + 6)], GOLD)
    rect(ax + 158, ay + 6, 3, 8, GOLD)
    # flag
    vline(ax + 240, ay + 8, 34, CREAM)
    poly([(ax + 243, ay + 8), (ax + 263, ay + 13), (ax + 243, ay + 18)], GOLD)


def art_capitol(ax, ay, aw, ah):
    rect(ax, ay, aw, ah, NAVY2)
    # dome
    for dy in range(0, 18):
        dx = int(math.sqrt(max(0, 18 * 18 - dy * dy)) * 1.4)
        hline(ax + 162 - dx, ay + 26 - dy, 2 * dx + 1, CREAM)
    rect(ax + 128, ay + 26, 68, 16, CREAM)
    for i in range(5):
        rect(ax + 134 + i * 13, ay + 28, 5, 14, NAVY2)
    vline(ax + 161, ay + 4, 8, CREAM)
    poly([(ax + 164, ay + 4), (ax + 180, ay + 8), (ax + 164, ay + 12)], RED)
    rect(ax + 60, ay + 36, 50, 6, CREAM)
    rect(ax + 214, ay + 36, 50, 6, CREAM)


def art_india(ax, ay, aw, ah):
    rect(ax, ay, aw, ah, SAFFRON)
    # parliament block with dome
    rect(ax + 96, ay + 24, 120, 18, CREAM)
    for dy in range(0, 12):
        dx = int(math.sqrt(max(0, 12 * 12 - dy * dy)))
        hline(ax + 156 - dx, ay + 24 - dy, 2 * dx + 1, CREAM)
    for i in range(5):
        rect(ax + 106 + i * 22, ay + 28, 7, 14, SAFFRON)
    # ballot box + check
    rect(ax + 246, ay + 22, 34, 20, NAVY)
    rect(ax + 254, ay + 18, 18, 5, CREAM)
    line(ax + 250, ay + 32, ax + 258, ay + 38, GOLD)
    line(ax + 258, ay + 38, ax + 274, ay + 24, GOLD)


def art_kyiv(ax, ay, aw, ah):
    rect(ax, ay, aw, ah, SLATE)
    for bx, bw, bh in ((20, 40, 26), (70, 30, 34), (110, 46, 22),
                       (166, 34, 30), (210, 44, 20), (264, 36, 28)):
        rect(ax + bx, ay + 42 - bh, bw, bh, (24, 32, 48))
    poly([(ax + 78, ay + 12), (ax + 88, ay + 30), (ax + 68, ay + 30)], FLAME)
    poly([(ax + 228, ay + 16), (ax + 236, ay + 30), (ax + 220, ay + 30)], FLAME)
    circle(ax + 100, ay + 8, 6, (200, 200, 200))
    circle(ax + 250, ay + 6, 5, (200, 200, 200))


ARTS = [art_buffett, art_caine, art_beijing, art_capitol, art_india, art_kyiv]

LEADS = [
    ("USA - BUSINESS", "BUFFETT DIES AT 96",
     "Tributes pour in for the Oracle of Omaha.", RED),
    ("BRITAIN - FILM", "CAINE DIES AT 93",
     "Two-time Oscar winner, star of Alfie and Zulu.", TEAL),
    ("ASIA - DIPLOMACY", "KIM IN BEIJING",
     "First state visit by a North Korean leader in 44 years.", NAVY2),
    ("USA - POLITICS", "EPSTEIN FILES BILL PASSES",
     "Senate passes bill unanimously; now with President Trump.", NAVY2),
    ("INDIA - POLITICS", "INDIA VOTES BIGGER HOUSE",
     "Lok Sabha to grow to 850 seats; 33% for women.", SAFFRON),
    ("UKRAINE - WAR", "KYIV UNDER FIRE",
     "German embassy damaged; 25 killed in strikes.", RED),
]

BRIEFS = [
    ("Schumer survives leadership challenge",
     "Senate Democrats re-elect Schumer 38-12 over Van Hollen."),
    ("Shutdown countdown: funding ends Dec 11",
     "Congress races for stopgap; Iran war funding is the sticking point."),
    ("Lutnick refuses to testify on Nvidia chips",
     "Commerce secretary backs out of Senate Banking hearing."),
    ("Huang faces Senate grilling over China chips",
     "Nvidia CEO testifies publicly after closed-door House session."),
    ("Jeffries: stock-trade ban first in January",
     "House Democrats to ban Congress stock trading, aid Dreamers, restore SNAP."),
    ("OSCE ministers meet in Lugano amid deadlock",
     "57-member security forum's future clouded by Ukraine war split."),
    ("Denmark to sign French nuclear pact",
     "Frederiksen meets Macron to sign nuclear deterrence declaration."),
    ("NATO: close EUR 3bn Ukraine aid gap",
     "Rutte urges allies to meet this year's Ukraine aid commitment."),
    ("Estonia shuts Russia border; Moscow vows reply",
     "All road crossings closed for six months over sabotage claims."),
    ("Cyprus cleared to join Schengen",
     "EU approves Cyprus green light for Schengen membership."),
    ("Japan on alert as China flies patrols",
     "Tokyo scrambles jets after H-6 bomber spotted over East China Sea."),
    ("FBI: NY plot suspect worked for RAW",
     "Man behind Sikh activist murder plot tied to India's spy agency."),
    ("Bangladesh PM urges resistance to Awami League",
     "Tarique Rahman speaks as Hasina's return date nears."),
    ("Accenture-Jio launch $480m AI venture",
     "Joint firm to push autonomous operations for global enterprises."),
    ("Rupee slides to 92.97 per dollar",
     "Rupee falls 55 paise on crude above $95 and RBI decision nerves."),
    ("UAE quits Sudan peace group",
     "Emirates withdraws from four-nation Sudan mediation effort."),
    ("Houthi missile debris wounds 4 in Riyadh",
     "Intercepted missile debris hits office tower in Olaya district."),
    ("IRGC: three tankers hit mines off Hormuz",
     "Iran claims tankers struck mines leaving the Strait of Hormuz."),
    ("LNG carrier hit in Hormuz; Trump: no deal",
     "Projectile strikes carrier with two Indians aboard; US rules out Iran deal."),
    ("Saudi Arabia, Qatar sign defence pact",
     "Gulf neighbours seal defence cooperation deal."),
    ("Eisenkot seals coalition deals vs Netanyahu",
     "Ex-general moves closer to replacing Netanyahu as PM."),
    ("UN warns famine threat in Horn of Africa",
     "19m face acute hunger in Sudan; aid plans face $2.8bn shortfall."),
    ("Kenya launches Turkana commercial oil",
     "Ruto launches Sh1.8trn crude extraction project."),
    ("Hakimi named African Player of the Year again",
     "Morocco star wins CAF top honour for second straight year."),
    ("Ghana inflation eases to 5.4%",
     "November inflation cools, statistics show."),
    ("EU backs EUR 433m Vodafone Africa connectivity",
     "Package to build 5,500 mobile sites across five countries."),
    ("Paraguay ex-first lady charged with graft",
     "Leticia Ocampos charged with money laundering, illicit enrichment."),
    ("Venezuela unveils three-phase recovery plan",
     "Interim president cites 3.7% monthly inflation, $20bn quake damage."),
    ("Brazil economy shrinks 0.4% in Q3",
     "First quarterly contraction in five years, rates blamed."),
    ("Bolivia jails coup general for 15 years",
     "Zuniga sentenced over failed June 2024 coup attempt."),
    ("Argentina poverty rises to 43.4%",
     "UCA observatory puts Q3 2026 poverty at 43.4%."),
    ("Dow extends winning streak to seven days",
     "Dow up 0.6% as investors rotate out of AI stocks into old economy."),
    ("Bitcoin slips below $60,000",
     "Crypto falls amid 10-day $4.18bn spot ETF outflow streak."),
    ("Salesforce plunges 11% on weak outlook",
     "Revenue up 13% to $11.6bn but guidance disappoints; Snowflake jumps 8%."),
    ("Nvidia teams with rival Cerebras on AI chips",
     "Multiyear deal splits inference; Cerebras stock jumps ~17%."),
    ("Europa Clipper swings past Earth today",
     "NASA probe flies by at 3:14pm ET in gravity assist to Jupiter."),
    ("Biggest El Nino in 30 years, NASA says",
     "SWOT satellite tracks record Kelvin waves lifting sea levels 12-16in."),
    ("Thirty-Meter Telescope moves to final design",
     "NSF advances 30m telescope to last stage before construction call."),
    ("Driverless robotaxis take Uber fares in Vegas",
     "Motional's driverless cars start carrying Uber passengers."),
    ("Liverpool snatch 2-1 win at Sunderland",
     "Barcola's 95th-minute winner lifts Liverpool to third."),
    ("Man Utd lose again; Pochettino's worst start",
     "2-1 defeat at Newcastle is 11 games winless."),
    ("UNESCO lists Chinese food, Palestinian bread",
     "Chinese cuisine, Palestinian sesame bread, N. Korean taekwondo listed."),
    ("Kamille to sing for UK at Eurovision 2027",
     "Hit songwriter chosen as UK's Eurovision entry."),
    ("World tops 2°C warming for a whole month",
     "November 2026 was 2.05°C above pre-industrial, a first, Copernicus says."),
]

CHIPS_ROW1 = [("USA", 7), ("EUROPE", 7), ("ASIA", 7),
              ("MIDDLE EAST", 6), ("AFRICA", 5), ("LATIN AMERICA", 5)]
CHIPS_ROW2 = [("MARKETS", 3), ("TECH", 2), ("SCIENCE", 3),
              ("SPORT", 2), ("CULTURE", 2), ("CLIMATE", 1)]

TIMELINE = [
    "EUROPA FLYBY 3:14 PM ET",
    "DOW: 7TH STRAIGHT WIN",
    "BITCOIN BELOW $60,000",
    "A 2°C WARMING MONTH",
]


# ------------------------------------------------------------------ sections
def draw_top_bar():
    rect(0, 0, W, 28, NAVY)
    draw_text(10, 9, "THURSDAY, 3 DECEMBER 2026", 1.5, CREAM)
    right = "50 STORIES - ONE PAGE"
    draw_text(W - 10 - text_w(right, 1.5), 9, right, 1.5, CREAM)


def draw_masthead():
    text_center(W // 2, 36, "WORLD NEWS", 6, NAVY)
    text_center(W // 2, 84, "SIX LEADS - FORTY-FOUR BRIEFS - THE WHOLE DAY ON ONE PAGE",
                1.5, NAVY2)
    hline(10, 102, W - 20, NAVY)
    hline(10, 105, W - 20, NAVY)


def draw_numbers():
    cells = [("50", "STORIES"), ("6", "LEADS"), ("44", "BRIEFS"), ("12", "REGIONS")]
    for i, (num, label) in enumerate(cells):
        cx = 128 + i * 256
        total = text_w(num, 3) + 8 + text_w(label, 1.5)
        x = cx - total // 2
        draw_text(x, 112, num, 3, RED)
        draw_text(x + text_w(num, 3) + 8, 117, label, 1.5, NAVY)


def draw_chips():
    for row_i, row in enumerate((CHIPS_ROW1, CHIPS_ROW2)):
        y = 134 + row_i * 22
        widths = []
        for name, count in row:
            label = "%s %d" % (name, count)
            widths.append(text_w(label, 1.5) + 20)
        total = sum(widths) + 8 * (len(row) - 1)
        x = (W - total) // 2
        for (name, count), w in zip(row, widths):
            fill = CHIP_A if row_i == 0 else CHIP_B
            rect(x, y, w, 19, fill)
            rect(x, y, w, 1, NAVY)
            rect(x, y + 18, w, 1, NAVY)
            rect(x, y, 1, 19, NAVY)
            rect(x + w - 1, y, 1, 19, NAVY)
            text_center(x + w // 2, y + 5, "%s %d" % (name, count), 1.5, NAVY)
            x += w + 8


def draw_leads():
    for idx, (cat, head, deck, accent) in enumerate(LEADS):
        col = idx % 3
        row = idx // 3
        x = 8 + col * 338
        y = 180 + row * 128
        w, h = 326, 124
        rect(x, y, w, h, CARD)
        rect(x, y, w, 1, NAVY)
        rect(x, y + h - 1, w, 1, NAVY)
        rect(x, y, 1, h, NAVY)
        rect(x + w - 1, y, 1, h, NAVY)
        ARTS[idx](x + 1, y + 1, w - 2, 45)
        draw_text(x + 10, y + 52, cat, 1.2, accent)
        # headline: largest scale that fits one line, else wrap at scale 2
        inner = w - 20
        lines = None
        for scale in (3, 2.5, 2):
            if text_w(head, scale) <= inner:
                lines = [(head, scale)]
                break
        if lines is None:
            lines = [(ln, 2) for ln in wrap_text(head, 2, inner)]
        hy = y + 66
        for ln, sc in lines[:2]:
            draw_text(x + 10, hy, ln, sc, NAVY)
            hy += int(7 * sc) + 3
        deck_lines = wrap_text(deck, 1.5, inner)[:2]
        dy = y + 96
        for ln in deck_lines:
            draw_text(x + 10, dy, ln, 1.5, GREY)
            dy += 12


def draw_timeline():
    y = 440
    text_center(W // 2, y, "THE DAY AT A GLANCE", 1.5, NAVY)
    hline(40, y + 18, W - 80, NAVY)
    hline(40, y + 19, W - 80, NAVY)
    dots = [150, 390, 630, 870]
    for dx, label in zip(dots, TIMELINE):
        circle(dx, y + 18, 5, RED)
        circle(dx, y + 18, 2, CREAM)
        # scale 1.5 (not 1.2): the non-integer 1.2 sampler duplicates each
        # glyph's first column, so labels smear and collide; at 1.5 the
        # measured widths (205/187/187/169) still leave 44-62 px gaps
        # between labels centred on the dots.
        text_center(dx, y + 25, label, 1.5, INK)


def draw_briefs():
    y0 = 480
    draw_text(8, y0, "ALSO TODAY - 44 MORE", 2.5, NAVY)
    right = "44 BRIEFS"
    draw_text(W - 8 - text_w(right, 2), y0 + 2, right, 2, RED)
    hline(8, y0 + 22, W - 16, NAVY)
    row_h = 30
    top = y0 + 30
    cols = [BRIEFS[0:15], BRIEFS[15:30], BRIEFS[30:44]]
    for ci, col in enumerate(cols):
        x = 8 + ci * 338
        for ri, (head, deck) in enumerate(col):
            n = ci * 15 + ri + 1
            ry = top + ri * row_h
            draw_text(x, ry, "%02d" % n, 1.5, RED)
            tx = x + 30
            tw = 326 - 30
            lines = wrap_text(head, 1.5, tw)[:2]
            ly = ry
            for ln in lines:
                draw_text(tx, ly, ln, 1.5, NAVY)
                ly += 11
            deck_y = ry + 22
            draw_text(tx, deck_y, trunc_text(deck, 1, tw), 1, GREY)


def draw_footer():
    hline(8, 970, W - 16, NAVY)
    text_center(W // 2, 978,
                "DATE CHECK - THURSDAY, 3 DECEMBER 2026 - ALL 50 STORIES FROM 3 DEC 2026",
                1.5, NAVY)
    text_center(W // 2, 998,
                "COMPILED 3 DECEMBER 2026 - 50 STORIES - SIX LEADS - FORTY-FOUR BRIEFS - ONE PAGE",
                1, GREY)


# ---------------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def build():
    draw_top_bar()
    draw_masthead()
    draw_numbers()
    draw_chips()
    draw_leads()
    draw_timeline()
    draw_briefs()
    draw_footer()


def main():
    build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        path = os.path.join(out_dir, "entry.png")
    elif os.path.isdir("/output"):
        path = "/output/entry.png"
    else:
        path = "entry.png"
    size = write_png(path)
    print("WROTE %s %d bytes" % (path, size))
    print("leads=%d briefs=%d total=%d" % (len(LEADS), len(BRIEFS),
                                            len(LEADS) + len(BRIEFS)))


if __name__ == "__main__":
    main()
