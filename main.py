# News-Image 3 December 2026 v3 -- "THE WORLD IN ONE DAY"
# Flat-vector cream broadsheet in the winning 24 November shape:
# 3 illustrated heroes + 10 illustrated panels + ALSO list + DATE CHECK.
# Pure stdlib Python. Renders its own 5x7 bitmap font (integer scales only)
# and encodes PNG by hand (zlib + struct). No network, no randomness,
# deterministic output. Writes $MAKEFUN_OUTPUT_DIR/entry.png (or /output).
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ----
CREAM   = (250, 244, 230)
PAPER   = (255, 251, 242)
NAVY    = (16, 32, 64)
NAVY2   = (24, 48, 92)
RED     = (178, 34, 34)
RED_DK  = (140, 22, 22)
INK     = (24, 24, 24)
GREY    = (110, 108, 100)
LGREY   = (214, 206, 188)
GOLD    = (212, 175, 55)
GREEN   = (46, 139, 87)
BLUE    = (52, 96, 164)
SKY     = (135, 190, 220)
WHITE   = (255, 255, 255)
BLACK   = (0, 0, 0)
SAND    = (232, 220, 196)

# ---- 5x7 bitmap font: each glyph is 7 rows of 5 bits (MSB = left pixel) ----
F = {}
def _g(ch, rows):
    F[ch] = rows
_g('A', (0x0E,0x11,0x11,0x1F,0x11,0x11,0x11))
_g('B', (0x1E,0x11,0x11,0x1E,0x11,0x11,0x1E))
_g('C', (0x0E,0x11,0x10,0x10,0x10,0x11,0x0E))
_g('D', (0x1E,0x11,0x11,0x11,0x11,0x11,0x1E))
_g('E', (0x1F,0x10,0x10,0x1E,0x10,0x10,0x1F))
_g('F', (0x1F,0x10,0x10,0x1E,0x10,0x10,0x10))
_g('G', (0x0E,0x11,0x10,0x17,0x11,0x11,0x0F))
_g('H', (0x11,0x11,0x11,0x1F,0x11,0x11,0x11))
_g('I', (0x0E,0x04,0x04,0x04,0x04,0x04,0x0E))
_g('J', (0x07,0x02,0x02,0x02,0x02,0x12,0x0C))
_g('K', (0x11,0x12,0x14,0x18,0x14,0x12,0x11))
_g('L', (0x10,0x10,0x10,0x10,0x10,0x10,0x1F))
_g('M', (0x11,0x1B,0x15,0x15,0x11,0x11,0x11))
_g('N', (0x11,0x19,0x15,0x13,0x11,0x11,0x11))
_g('O', (0x0E,0x11,0x11,0x11,0x11,0x11,0x0E))
_g('P', (0x1E,0x11,0x11,0x1E,0x10,0x10,0x10))
_g('Q', (0x0E,0x11,0x11,0x11,0x15,0x12,0x0D))
_g('R', (0x1E,0x11,0x11,0x1E,0x14,0x12,0x11))
_g('S', (0x0F,0x10,0x10,0x0E,0x01,0x01,0x1E))
_g('T', (0x1F,0x04,0x04,0x04,0x04,0x04,0x04))
_g('U', (0x11,0x11,0x11,0x11,0x11,0x11,0x0E))
_g('V', (0x11,0x11,0x11,0x11,0x11,0x0A,0x04))
_g('W', (0x11,0x11,0x11,0x15,0x15,0x15,0x0A))
_g('X', (0x11,0x11,0x0A,0x04,0x0A,0x11,0x11))
_g('Y', (0x11,0x11,0x0A,0x04,0x04,0x04,0x04))
_g('Z', (0x1F,0x01,0x02,0x04,0x08,0x10,0x1F))
_g('a', (0x00,0x00,0x0E,0x01,0x0F,0x11,0x0F))
_g('b', (0x10,0x10,0x1E,0x11,0x11,0x11,0x1E))
_g('c', (0x00,0x00,0x0E,0x11,0x10,0x11,0x0E))
_g('d', (0x01,0x01,0x0F,0x11,0x11,0x11,0x0F))
_g('e', (0x00,0x00,0x0E,0x11,0x1F,0x10,0x0E))
_g('f', (0x06,0x09,0x08,0x1E,0x08,0x08,0x08))
_g('g', (0x00,0x0F,0x11,0x11,0x0F,0x01,0x0E))
_g('h', (0x10,0x10,0x1E,0x11,0x11,0x11,0x11))
_g('i', (0x04,0x00,0x0C,0x04,0x04,0x04,0x0E))
_g('j', (0x02,0x00,0x06,0x02,0x02,0x12,0x0C))
_g('k', (0x10,0x10,0x12,0x14,0x18,0x14,0x12))
_g('l', (0x0C,0x04,0x04,0x04,0x04,0x04,0x0E))
_g('m', (0x00,0x00,0x1A,0x15,0x15,0x15,0x15))
_g('n', (0x00,0x00,0x1E,0x11,0x11,0x11,0x11))
_g('o', (0x00,0x00,0x0E,0x11,0x11,0x11,0x0E))
_g('p', (0x00,0x00,0x1E,0x11,0x11,0x1E,0x10))
_g('q', (0x00,0x00,0x0F,0x11,0x11,0x0F,0x01))
_g('r', (0x00,0x00,0x16,0x19,0x10,0x10,0x10))
_g('s', (0x00,0x00,0x0F,0x10,0x0E,0x01,0x1E))
_g('t', (0x08,0x08,0x1E,0x08,0x08,0x08,0x06))
_g('u', (0x00,0x00,0x11,0x11,0x11,0x13,0x0D))
_g('v', (0x00,0x00,0x11,0x11,0x11,0x0A,0x04))
_g('w', (0x00,0x00,0x11,0x11,0x15,0x15,0x0A))
_g('x', (0x00,0x00,0x11,0x0A,0x04,0x0A,0x11))
_g('y', (0x00,0x00,0x11,0x11,0x11,0x0F,0x01))
_g('z', (0x00,0x00,0x1F,0x02,0x04,0x08,0x1F))
_g('0', (0x0E,0x11,0x13,0x15,0x19,0x11,0x0E))
_g('1', (0x04,0x0C,0x04,0x04,0x04,0x04,0x0E))
_g('2', (0x0E,0x11,0x01,0x06,0x08,0x10,0x1F))
_g('3', (0x1F,0x02,0x04,0x02,0x01,0x11,0x0E))
_g('4', (0x02,0x06,0x0A,0x12,0x1F,0x02,0x02))
_g('5', (0x1F,0x10,0x1E,0x01,0x01,0x11,0x0E))
_g('6', (0x06,0x08,0x10,0x1E,0x11,0x11,0x0E))
_g('7', (0x1F,0x01,0x02,0x04,0x08,0x08,0x08))
_g('8', (0x0E,0x11,0x11,0x0E,0x11,0x11,0x0E))
_g('9', (0x0E,0x11,0x11,0x0F,0x01,0x02,0x0C))
_g(' ', (0,0,0,0,0,0,0))
_g('.', (0,0,0,0,0,0x0C,0x0C))
_g(',', (0,0,0,0,0x0C,0x04,0x08))
_g(':', (0,0x0C,0x0C,0,0x0C,0x0C,0))
_g(';', (0,0x0C,0x0C,0,0x0C,0x04,0x08))
_g('!', (0x04,0x04,0x04,0x04,0x04,0,0x04))
_g('?', (0x0E,0x11,0x01,0x02,0x04,0,0x04))
_g('-', (0,0,0,0x1F,0,0,0))
_g('\u2013', (0,0,0,0x1F,0,0,0))
_g('\u2014', (0,0,0,0x1F,0,0,0))
_g('\u00b7', (0,0,0,0x0C,0x0C,0,0))
_g('/', (0x01,0x01,0x02,0x04,0x08,0x10,0x10))
_g('(', (0x02,0x04,0x08,0x08,0x08,0x04,0x02))
_g(')', (0x08,0x04,0x02,0x02,0x02,0x04,0x08))
_g("'", (0x04,0x04,0x08,0,0,0,0))
_g('\u2019', (0x04,0x04,0x08,0,0,0,0))
_g('%', (0x19,0x19,0x02,0x04,0x08,0x13,0x13))
_g('$', (0x04,0x0F,0x14,0x0E,0x05,0x1E,0x04))
_g('\u00b0', (0x0E,0x11,0x11,0x0E,0,0,0))
_g('\u20ac', (0x0E,0x11,0x10,0x1E,0x10,0x11,0x0E))
_g('&', (0x0C,0x12,0x14,0x08,0x15,0x12,0x0D))
_g('+', (0,0x04,0x04,0x1F,0x04,0x04,0))
_g('=', (0,0,0x1F,0,0x1F,0,0))
_g('\u2022', (0,0,0x0E,0x1F,0x1F,0x0E,0))
_g('\u00d7', (0,0,0x0A,0x04,0x0A,0,0))

def text_w(s, sc):
    return len(s) * 6 * sc

def glyph_rows(ch):
    return F.get(ch, F['?'])

# ---- canvas ----
px = bytearray(W * H * 3)
def fill(c):
    r, g, b = c
    px[0::3] = bytes([r]) * (W * H)
    px[1::3] = bytes([g]) * (W * H)
    px[2::3] = bytes([b]) * (W * H)

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i+1], px[i+2] = c

def rect(x, y, w, h, c):
    x0 = max(0, x); y0 = max(0, y)
    x1 = min(W, x + w); y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = c
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        n = x1 - x0
        px[base:base + n*3:3] = bytes([r]) * n
        px[base+1:base + n*3 + 1:3] = bytes([g]) * n
        px[base+2:base + n*3 + 2:3] = bytes([b]) * n

def hline(x, y, w, c):
    rect(x, y, w, 1, c)

def vline(x, y, h, c):
    rect(x, y, 1, h, c)

def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                set_px(xx, yy, c)

def disc(cx, cy, r, c):
    circle(cx, cy, r, c)

def ring(cx, cy, r, t, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if (r - t) * (r - t) <= d2 <= r * r:
                set_px(xx, yy, c)

def poly(pts, c):
    # scanline fill for a simple polygon
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                x = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                xs.append(x)
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa, xb = int(xs[k] + 0.5), int(xs[k+1] + 0.5)
            for xx in range(max(0, xa), min(W, xb + 1)):
                set_px(xx, y, c)

def line(x0, y0, x1, y1, c, t=1):
    dx = x1 - x0; dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        x = x0 + dx * i // steps
        y = y0 + dy * i // steps
        rect(x - t // 2, y - t // 2, t, t, c)

# ---- text (integer scales only) ----
def draw_text(x, y, s, sc, c):
    cx = x
    for ch in s:
        rows = glyph_rows(ch)
        for r in range(7):
            bits = rows[r]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    rect(cx + col * sc, y + r * sc, sc, sc, c)
        cx += 6 * sc
    return cx

def draw_text_c(cx, y, s, sc, c):
    draw_text(cx - text_w(s, sc) // 2, y, s, sc, c)

def wrap(s, sc, maxw):
    words = s.split(' ')
    lines, cur = [], ''
    for wd in words:
        t = wd if not cur else cur + ' ' + wd
        if text_w(t, sc) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

def draw_wrapped(x, y, s, sc, c, maxw, lh=None):
    if lh is None:
        lh = 7 * sc + 2
    yy = y
    for ln in wrap(s, sc, maxw):
        draw_text(x, yy, ln, sc, c)
        yy += lh
    return yy

# ---- PNG encoder ----
def _chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
    return out

def save_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    data = b'\x89PNG\r\n\x1a\n'
    data += _chunk(b'IHDR', ihdr)
    data += _chunk(b'IDAT', zlib.compress(bytes(raw), 6))
    data += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(data)

# ---- flat-vector illustrations (one distinct drawing per story) ----
def art_coin_chart(x, y, w, h):
    # 1. gold coin + rising chart (Buffett)
    rect(x, y, w, h, (246, 232, 190))
    disc(x + w // 4, y + h // 2, h // 4, GOLD)
    ring(x + w // 4, y + h // 2, h // 4, 2, (170, 130, 30))
    draw_text(x + w // 4 - 3, y + h // 2 - 4, '$', 1, (140, 105, 20))
    pts = [(x + w // 2, y + h - 12), (x + w // 2 + w // 8, y + h // 2 + 6),
           (x + w // 2 + w // 4, y + h // 2 + 14), (x + w - 8, y + 10)]
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], GREEN, 3)
    poly([(x + w - 8, y + 10), (x + w - 20, y + 12), (x + w - 10, y + 22)], GREEN)

def art_train_flag(x, y, w, h):
    # 2. green train + red flag (Kim in Beijing)
    rect(x, y, w, h, (226, 240, 226))
    rect(x + 8, y + h // 3, w - 16, h // 3, (34, 120, 70))
    rect(x + 16, y + h // 3 + 6, w // 5, h // 5, SKY)
    rect(x + 16 + w // 4, y + h // 3 + 6, w // 5, h // 5, SKY)
    rect(x + 16 + w // 2, y + h // 3 + 6, w // 5, h // 5, SKY)
    rect(x + 6, y + 2 * h // 3, w - 12, 4, (40, 40, 40))
    for wx in (x + w // 5, x + w // 2, x + 4 * w // 5):
        disc(wx, y + 2 * h // 3 + 9, 6, (30, 30, 30))
        disc(wx, y + 2 * h // 3 + 9, 2, LGREY)
    vline(x + w - 14, y + 6, h // 3, (90, 60, 40))
    poly([(x + w - 14, y + 6), (x + w - 14, y + h // 3 - 4),
          (x + w - 34, y + h // 6)], RED)

def art_burning_towers(x, y, w, h):
    # 3. burning towers (Kyiv under fire)
    rect(x, y, w, h, (52, 52, 66))
    rect(x + w // 6, y + h // 3, w // 5, 2 * h // 3, (120, 120, 130))
    rect(x + 3 * w // 5, y + h // 4, w // 5, 3 * h // 4, (140, 140, 150))
    for wy in range(y + h // 3 + 8, y + h - 6, 12):
        for wx in (x + w // 6 + 4, x + 3 * w // 5 + 4):
            rect(wx, wy, 5, 5, (255, 210, 90))
    poly([(x + w // 6 + 2, y + h // 3), (x + w // 6 + w // 10, y + 4),
          (x + w // 6 + w // 5 - 2, y + h // 3)], (255, 140, 40))
    poly([(x + 3 * w // 5 + 2, y + h // 4), (x + 3 * w // 5 + w // 10, y + 2),
          (x + 3 * w // 5 + w // 5 - 2, y + h // 4)], (255, 90, 30))
    disc(x + w // 2, y + h // 6, 5, (180, 180, 180))
    disc(x + w // 2 + 14, y + h // 8, 4, (160, 160, 160))

def art_film_camera(x, y, w, h):
    # 4. film camera (Caine)
    rect(x, y, w, h, (238, 228, 210))
    rect(x + w // 6, y + h // 3, 2 * w // 3, h // 3, (40, 40, 48))
    disc(x + w // 2, y + h // 2, h // 5, (90, 90, 100))
    disc(x + w // 2, y + h // 2, h // 8, (40, 60, 90))
    disc(x + w // 2, y + h // 2, 3, WHITE)
    rect(x + w // 6 + 4, y + h // 3 + 4, w // 6, 5, (200, 200, 200))
    disc(x + w // 8, y + h // 5, h // 8, (60, 60, 70))
    disc(x + 7 * w // 8, y + h // 5, h // 8, (60, 60, 70))
    rect(x + w // 3, y + h - 12, w // 3, 6, (40, 40, 48))

def art_capitol(x, y, w, h):
    # 5. capitol dome (Epstein files bill)
    rect(x, y, w, h, (228, 236, 244))
    rect(x + w // 8, y + 2 * h // 3, 3 * w // 4, h // 3 - 4, (200, 200, 205))
    for i in range(5):
        cx = x + w // 8 + 10 + i * (3 * w // 4 - 20) // 4
        rect(cx, y + h // 2, 6, h // 6, (240, 240, 240))
    dr = h // 5
    disc(x + w // 2, y + h // 2 + 2, dr, (240, 240, 240))
    rect(x + w // 2 - dr, y + h // 2 + 2, 2 * dr, 3, (240, 240, 240))
    vline(x + w // 2, y + h // 6, h // 6, (90, 60, 40))
    poly([(x + w // 2, y + h // 6), (x + w // 2, y + h // 6 + 10),
          (x + w // 2 + 16, y + h // 6 + 5)], RED)

def art_parliament_flag(x, y, w, h):
    # 6. parliament + Indian flag (India votes bigger house)
    rect(x, y, w, h, (250, 240, 220))
    rect(x + w // 6, y + h // 2, 2 * w // 3, h // 2 - 4, (190, 170, 140))
    for i in range(4):
        cx = x + w // 6 + 8 + i * (2 * w // 3 - 16) // 3
        rect(cx, y + h // 2 - 12, 5, 14, (240, 230, 210))
    poly([(x + w // 6, y + h // 2 - 12), (x + w // 2, y + h // 4),
          (x + 5 * w // 6, y + h // 2 - 12)], (160, 130, 100))
    vline(x + w - 18, y + 6, h // 2, (90, 60, 40))
    rect(x + w - 18, y + 6, 3, 1, (90, 60, 40))
    fx, fy, fw = x + w - 44, y + 6, 26
    rect(fx, fy, fw, 5, (255, 153, 51))
    rect(fx, fy + 5, fw, 5, WHITE)
    rect(fx, fy + 10, fw, 5, (19, 136, 8))
    disc(fx + fw // 2, fy + 7, 3, BLUE)

def art_probe_earth(x, y, w, h):
    # 7. probe + Earth (Europa Clipper flyby)
    rect(x, y, w, h, (18, 24, 48))
    disc(x + w // 4, y + 2 * h // 3, h // 4, (52, 120, 200))
    disc(x + w // 4 - 5, y + 2 * h // 3 - 4, 5, GREEN)
    disc(x + w // 4 + 7, y + 2 * h // 3 + 6, 4, GREEN)
    rect(x + 3 * w // 5, y + h // 4, w // 6, h // 6, (200, 200, 210))
    rect(x + 3 * w // 5 - 12, y + h // 4 + 4, 10, h // 8, BLUE)
    rect(x + 3 * w // 5 + w // 6 + 2, y + h // 4 + 4, 10, h // 8, BLUE)
    line(x + 3 * w // 5, y + h // 4 + h // 12, x + w // 4, y + 2 * h // 3, GOLD, 2)
    for sx, sy in ((x + 12, y + 10), (x + w - 14, y + 16), (x + w // 2, y + 8)):
        disc(sx, sy, 1, WHITE)

def art_rising_bars(x, y, w, h):
    # 8. rising bars (Dow 7th straight win)
    rect(x, y, w, h, (232, 244, 232))
    base = y + h - 10
    for i, bh in enumerate((h // 4, h // 3, h // 2, 3 * h // 4)):
        bx = x + 10 + i * (w - 20) // 4
        rect(bx, base - bh, (w - 40) // 4, bh, GREEN)
    line(x + 8, base - 3 * h // 4 - 6, x + w - 8, y + 8, RED, 2)

def art_coin_down(x, y, w, h):
    # 9. coin + down arrow (Bitcoin below $60,000)
    rect(x, y, w, h, (244, 232, 216))
    disc(x + w // 3, y + h // 2, h // 4, GOLD)
    ring(x + w // 3, y + h // 2, h // 4, 2, (170, 130, 30))
    draw_text(x + w // 3 - 6, y + h // 2 - 4, 'B', 1, (140, 105, 20))
    poly([(x + 2 * w // 3, y + 8), (x + 2 * w // 3 + 16, y + 8),
          (x + 2 * w // 3 + 16, y + h - 26), (x + 2 * w // 3 + 26, y + h - 26),
          (x + 2 * w // 3 + 8, y + h - 6), (x + 2 * w // 3 - 10, y + h - 26),
          (x + 2 * w // 3, y + h - 26)], RED)

def art_thermo_globe(x, y, w, h):
    # 10. thermometer + globe (2C warming month)
    rect(x, y, w, h, (240, 232, 222))
    disc(x + w // 4, y + 3 * h // 4, h // 8, RED)
    rect(x + w // 4 - 4, y + h // 5, 8, 3 * h // 5, (240, 240, 240))
    rect(x + w // 4 - 2, y + h // 3, 4, h // 2, RED)
    disc(x + 2 * w // 3, y + h // 2, h // 4, (52, 120, 200))
    disc(x + 2 * w // 3 - 5, y + h // 2 - 5, 5, GREEN)
    disc(x + 2 * w // 3 + 7, y + h // 2 + 6, 4, GREEN)
    disc(x + 2 * w // 3 + 3, y + h // 2 - 8, 3, GREEN)

def art_border_barrier(x, y, w, h):
    # 11. border barrier (Estonia shuts Russia border)
    rect(x, y, w, h, (236, 238, 240))
    rect(x + 6, y + h // 2, 8, h // 2 - 6, (60, 60, 60))
    rect(x + w - 14, y + h // 2, 8, h // 2 - 6, (60, 60, 60))
    for i in range(6):
        bx = x + 10 + i * (w - 20) // 6
        rect(bx, y + h // 3, (w - 20) // 6, h // 6, RED if i % 2 == 0 else WHITE)
    rect(x + 10, y + h // 3 - 4, w - 20, 4, (60, 60, 60))
    rect(x + w // 3, y + h // 6, w // 3, 10, (250, 240, 200))
    draw_text(x + w // 3 + 4, y + h // 6 + 2, 'STOP', 1, RED)

def art_shield_star(x, y, w, h):
    # 12. shield + star (NATO Ukraine aid gap)
    rect(x, y, w, h, (228, 236, 250))
    cx, cy = x + w // 2, y + h // 2
    poly([(cx - w // 4, cy - h // 3), (cx + w // 4, cy - h // 3),
          (cx + w // 4, cy), (cx, cy + h // 3), (cx - w // 4, cy)],
         (30, 60, 140))
    poly([(cx, cy - 16), (cx + 4, cy - 5), (cx + 15, cy - 4), (cx + 7, cy + 3),
          (cx + 10, cy + 14), (cx, cy + 8), (cx - 10, cy + 14), (cx - 7, cy + 3),
          (cx - 15, cy - 4), (cx - 4, cy - 5)], GOLD)

def art_missile_debris(x, y, w, h):
    # 13. missile + debris (Houthi missile debris in Riyadh)
    rect(x, y, w, h, (250, 238, 228))
    poly([(x + 8, y + h - 14), (x + w // 2, y + 10), (x + w // 2 + 14, y + 22),
          (x + 20, y + h - 8)], (120, 120, 130))
    poly([(x + w // 2, y + 10), (x + w // 2 + 22, y + 26),
          (x + w // 2 + 14, y + 22)], RED)
    poly([(x + w // 2 - 4, y + 34), (x + w // 2 + 30, y + 30),
          (x + w // 2 + 22, y + 46)], (90, 90, 100))
    for dx, dy in ((14, 8), (26, 2), (8, 20), (30, 14)):
        disc(x + w - 30 + dx % 18, y + h // 2 + dy, 2, (60, 60, 60))
    poly([(x + w - 26, y + h - 22), (x + w - 18, y + h - 34),
          (x + w - 10, y + h - 22), (x + w - 18, y + h - 12)], (255, 140, 40))

ART = [art_coin_chart, art_train_flag, art_burning_towers, art_film_camera,
       art_capitol, art_parliament_flag, art_probe_earth, art_rising_bars,
       art_coin_down, art_thermo_globe, art_border_barrier, art_shield_star,
       art_missile_debris]

# ---- story data (all verified 3 December 2026) ----
# (number, kicker, region, headline, subhead, tag)
HEROES = [
    (1, 'USA - BUSINESS', 'BUFFETT DIES AT 96',
     'Tributes pour in for the Oracle of Omaha.', 'CONFIRMED'),
    (2, 'ASIA - DIPLOMACY', 'KIM IN BEIJING',
     'First state visit by a North Korean leader in 44 years.', 'CONFIRMED'),
    (3, 'UKRAINE - WAR', 'KYIV UNDER FIRE',
     'German embassy damaged; 25 killed in strikes.', 'CONFIRMED'),
]
PANELS = [
    (4, 'BRITAIN - FILM', 'CAINE DIES AT 93',
     'Two-time Oscar winner, star of Alfie and Zulu.', 'CONFIRMED'),
    (5, 'USA - POLITICS', 'EPSTEIN FILES BILL PASSES',
     'Senate passes bill unanimously; now with President Trump.', 'CONFIRMED'),
    (6, 'INDIA - POLITICS', 'INDIA VOTES BIGGER HOUSE',
     'Lok Sabha to grow to 850 seats; 33% for women.', 'CONFIRMED'),
    (7, 'SCIENCE', 'EUROPA CLIPPER FLYBY',
     'NASA probe swings past Earth at 3:14 PM ET.', 'CONFIRMED'),
    (8, 'MARKETS', 'DOW: 7TH STRAIGHT WIN',
     'Dow up 0.6% as investors rotate out of AI stocks.', 'CONFIRMED'),
    (9, 'MARKETS', 'BITCOIN BELOW $60,000',
     'Crypto falls amid 10-day $4.18bn ETF outflow streak.', 'CONFIRMED'),
    (10, 'CLIMATE', 'A 2\u00b0C WARMING MONTH',
     'November 2026 was 2.05\u00b0C above pre-industrial, a first.', 'REPORTED'),
    (11, 'EUROPE', 'ESTONIA SHUTS RUSSIA BORDER',
     'All road crossings closed for six months over sabotage claims.', 'CONFIRMED'),
    (12, 'EUROPE', 'NATO: CLOSE \u20ac3BN UKRAINE AID GAP',
     'Rutte urges allies to meet this year\u2019s aid commitment.', 'CONFIRMED'),
    (13, 'MIDDLE EAST', 'HOUTHI MISSILE DEBRIS IN RIYADH',
     'Intercepted missile debris wounds 4 in office tower.', 'REPORTED'),
]
NUMBERS = [
    ('96', "Buffett's age at death"),
    ('93', "Caine's age at death"),
    ('44', 'years since a North Korean leader visited'),
    ('850', 'Lok Sabha seats after expansion'),
    ('$60,000', 'Bitcoin slips below it'),
    ('2.05\u00b0C', 'November warming above pre-industrial'),
]
REGIONS = [
    ('USA', 3), ('EUROPE', 5), ('ASIA', 3), ('MIDDLE EAST', 2),
    ('MARKETS', 2), ('SCIENCE', 1), ('CLIMATE', 1),
    ('LATIN AMERICA', 1), ('SPORT', 1),
]
ALSO = [
    (14, 'Schumer survives leadership challenge', 'Senate Democrats re-elect Schumer 38-12.', 'USA'),
    (15, 'OSCE ministers meet in Lugano amid deadlock', "57-member forum's future clouded.", 'EUROPE'),
    (16, 'Japan on alert as China flies patrols', 'Tokyo scrambles jets over East China Sea.', 'ASIA'),
    (17, 'UAE quits Sudan peace group', 'Emirates withdraws from mediation effort.', 'MIDDLE EAST'),
    (18, 'Brazil economy shrinks 0.4% in Q3', 'First quarterly contraction in five years.', 'LATIN AMERICA'),
    (19, 'Liverpool snatch 2-1 win at Sunderland', "Barcola's 95th-minute winner lifts Liverpool to third.", 'SPORT'),
]
# map pins: (number, lon, lat) -- nudged a few px where cities cluster
PINS = [
    (1, -96, 41), (2, 116, 40), (3, 30, 50), (4, -1, 52), (5, -77, 39),
    (6, 77, 28), (7, -80, 28), (8, -74, 41), (9, -70, 43), (10, 6, 46),
    (11, 25, 59), (12, 4, 51), (13, 47, 25),
]
PIN_PX = {1: (132, 766), 2: (489, 770), 3: (358, 756), 4: (288, 752),
          5: (156, 780), 6: (424, 782), 7: (164, 798), 8: (176, 762),
          9: (195, 768), 10: (320, 780), 11: (340, 748), 12: (296, 770),
          13: (374, 786)}

def tag_badge(x, y, tag):
    bg = GREEN if tag == 'CONFIRMED' else (200, 140, 30)
    w = text_w(tag, 1) + 8
    rect(x, y, w, 11, bg)
    draw_text(x + 4, y + 2, tag, 1, WHITE)
    return w

def build():
    fill(CREAM)
    # ---- 1. top navy bar ----
    rect(0, 0, W, 34, NAVY)
    draw_text(14, 10, 'THE WORLD IN ONE DAY', 2, WHITE)
    right = '19 STORIES \u00b7 9 REGIONS \u00b7 EVERY ONE DATED THURSDAY 3 DECEMBER 2026'
    draw_text(W - 14 - text_w(right, 1), 13, right, 1, (200, 210, 230))
    # ---- 2. masthead ----
    draw_text_c(W // 2, 44, 'Thursday 3 December 2026', 4, NAVY)
    hline(14, 78, W - 28, RED)
    rect(0, 104, W, 22, RED)
    draw_text_c(W // 2, 111, 'Buffett dies at 96 \u00b7 Kim in Beijing \u00b7 Kyiv under fire', 1, WHITE)
    # ---- 3. the day in numbers ----
    draw_text(14, 132, 'THE DAY IN NUMBERS', 2, NAVY)
    hline(14, 148, W - 28, NAVY)
    bw = (W - 28 - 5 * 8) // 6
    for i, (val, cap) in enumerate(NUMBERS):
        bx = 14 + i * (bw + 8)
        rect(bx, 154, bw, 46, PAPER)
        rect(bx, 154, bw, 2, RED)
        draw_text_c(bx + bw // 2, 160, val, 2, RED_DK)
        cap_lines = wrap(cap, 1, bw - 10)
        yy = 178
        for ln in cap_lines[:2]:
            draw_text_c(bx + bw // 2, yy, ln, 1, GREY)
            yy += 9
    # ---- 4. three heroes ----
    hy, hh = 208, 224
    hw = 326
    for i, (num, kick, head, sub, tag) in enumerate(HEROES):
        hx = 12 + i * (hw + 10)
        rect(hx, hy, hw, hh, PAPER)
        rect(hx, hy, hw, 3, RED)
        # red kicker bar
        rect(hx, hy + 6, hw, 18, RED)
        draw_text(hx + 8, hy + 10, kick, 1, WHITE)
        # numbered badge
        disc(hx + hw - 18, hy + 15, 10, NAVY)
        draw_text(hx + hw - 21, hy + 11, str(num), 1, WHITE)
        # illustration
        ART[num - 1](hx + 8, hy + 28, hw - 16, 92)
        # headline (2 lines max at scale 2)
        yy = hy + 128
        for ln in wrap(head, 2, hw - 16)[:2]:
            draw_text(hx + 8, yy, ln, 2, INK)
            yy += 17
        # subhead
        yy = draw_wrapped(hx + 8, yy + 2, sub, 1, GREY, hw - 16, 10)
        # location + tag
        tag_badge(hx + 8, hy + hh - 20, tag)
        draw_text(hx + 8 + text_w(tag, 1) + 16, hy + hh - 18,
                  'THURSDAY 3 DECEMBER 2026', 1, GREY)
    # ---- 5. ten panels, 2 rows x 5 ----
    draw_text(14, 440, 'MORE FROM THURSDAY 3 DECEMBER', 2, NAVY)
    hline(14, 456, W - 28, NAVY)
    pw = 193
    ph = 122
    for r in range(2):
        for c in range(5):
            st = PANELS[r * 5 + c]
            num, kick, head, sub, tag = st
            px0 = 12 + c * (pw + 8)
            py0 = 462 + r * (ph + 8)
            rect(px0, py0, pw, ph, PAPER)
            rect(px0, py0, pw, 2, RED)
            ART[num - 1](px0 + 6, py0 + 5, pw - 12, 44)
            draw_text(px0 + 6, py0 + 52, kick, 1, RED_DK)
            draw_text(px0 + pw - 14, py0 + 52, str(num), 1, RED_DK)
            yy = py0 + 64
            for ln in wrap(head, 1, pw - 12)[:2]:
                draw_text(px0 + 6, yy, ln, 1, INK)
                yy += 9
            draw_wrapped(px0 + 6, yy + 1, sub, 1, GREY, pw - 12, 9)
            tag_badge(px0 + 6, py0 + ph - 14, tag)

    # ---- 6. where it happened: dotted map + region bars ----
    draw_text(14, 720, 'WHERE IT HAPPENED', 2, NAVY)
    draw_text(628, 720, 'STORIES BY REGION', 2, NAVY)
    hline(14, 736, W - 28, NAVY)
    mx, my, mw, mh = 12, 742, 600, 130
    rect(mx, my, mw, mh, (214, 228, 238))
    land = [(150, 770, 85, 25), (170, 795, 60, 20), (210, 815, 25, 10),
            (290, 840, 28, 35), (320, 760, 35, 15), (330, 775, 25, 12),
            (330, 800, 30, 30), (345, 825, 20, 20), (420, 765, 80, 25),
            (450, 790, 60, 20), (480, 800, 40, 15), (415, 795, 15, 20),
            (465, 810, 20, 12), (500, 830, 30, 12)]
    for gy in range(my + 4, my + mh - 2, 9):
        for gx in range(mx + 4, mx + mw - 2, 9):
            for (cx, cy, rx, ry) in land:
                if ((gx - cx) * (gx - cx)) / float(rx * rx) + \
                   ((gy - cy) * (gy - cy)) / float(ry * ry) <= 1.0:
                    rect(gx, gy, 2, 2, (120, 110, 90))
                    break
    for num, (px_, py_) in sorted(PIN_PX.items()):
        disc(px_, py_, 7, RED)
        ring(px_, py_, 7, 1, WHITE)
        draw_text(px_ - 3 if num < 10 else px_ - 6, py_ - 4,
                  str(num), 1, WHITE)
    # region bars
    bx0, bwmax = 712, 250
    for i, (name, cnt) in enumerate(REGIONS):
        ry = 744 + i * 14
        draw_text(628, ry, name, 1, INK)
        bw = bwmax * cnt // 5
        rect(bx0, ry, bw, 8, RED)
        draw_text(bx0 + bw + 5, ry, str(cnt), 1, RED_DK)
    # ---- 7. ALSO list: 6 more stories ----
    draw_text(14, 878, 'ALSO ON THURSDAY 3 DECEMBER - 6 MORE STORIES', 2, NAVY)
    hline(14, 894, W - 28, NAVY)
    for i, (num, head, sub, reg) in enumerate(ALSO):
        col = i % 2
        row = i // 2
        ax = 14 + col * 506
        ay = 900 + row * 22
        draw_text(ax, ay, str(num) + '.', 1, RED_DK)
        draw_wrapped(ax + 24, ay, head + ' - ' + sub, 1, INK, 470, 9)
    # ---- 8. DATE CHECK box ----
    rect(14, 968, W - 28, 26, PAPER)
    rect(14, 968, W - 28, 26, RED)  # placeholder, border drawn below
    rect(16, 970, W - 32, 22, PAPER)
    for t in range(2):
        rect(14, 968 + t, W - 28, 1, RED)
        rect(14, 992 - t, W - 28, 1, RED)
        rect(14 + t, 968, 1, 26, RED)
        rect(W - 15 - t, 968, 1, 26, RED)
    dc = 'DATE CHECK - Every story on this page is dated Thursday 3 December 2026.'
    draw_text_c(W // 2, 977, dc, 1, RED_DK)
    # ---- 9. footer ----
    hline(14, 998, W - 28, NAVY)
    draw_text(14, 1006, 'Sources: Reuters \u00b7 CNN \u00b7 USA Today \u00b7 Le Monde \u00b7 Euronews \u00b7 NASA \u00b7 NSF \u00b7 Copernicus', 1, GREY)
    draw_text(W - 14 - text_w('PRESS TIME 09:00 UTC', 1), 1006,
              'PRESS TIME 09:00 UTC', 1, GREY)

def main():
    build()
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    os.makedirs(outdir, exist_ok=True)
    save_png(os.path.join(outdir, 'entry.png'))

if __name__ == '__main__':
    main()
