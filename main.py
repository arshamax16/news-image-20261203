#!/usr/bin/env python3
"""World news of Thursday 3 December 2026, summed up in one flat-vector image.

Draws a 1024x1024 PNG with a pure-stdlib rasterizer and PNG encoder:
no network, no fonts on disk, no third-party packages. Deterministic:
every run writes byte-identical output.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

CREAM = (246, 241, 227)
WHITE = (255, 255, 255)
INK = (26, 26, 26)
MUTED = (90, 90, 90)
NAVY = (22, 35, 61)
GOLD = (227, 179, 65)
BORDER = (216, 210, 196)
GREEN = (46, 125, 50)
RED = (166, 25, 46)
TEAL = (20, 82, 74)
SAFFRON = (217, 123, 41)
SKY = (232, 238, 245)

# 5x7 bitmap font, one row per string, "#" = filled pixel.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01110", "10010", "01110", "01001", "01110", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        buf = bytearray(w * h * 3)
        for i in range(w * h):
            buf[i * 3] = bg[0]
            buf[i * 3 + 1] = bg[1]
            buf[i * 3 + 2] = bg[2]
        self.px = buf

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, yy, c)

    def ring(self, cx, cy, r0, r1, c):
        for yy in range(cy - r1, cy + r1 + 1):
            for xx in range(cx - r1, cx + r1 + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if r0 * r0 <= d2 <= r1 * r1:
                    self.set(xx, yy, c)

    def polygon(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    t = (yy - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for xx in range(int(math.ceil(xs[k])), int(xs[k + 1]) + 1):
                    self.set(xx, yy, c)

    def line(self, x1, y1, x2, y2, c, width=1):
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        r = max(1, width // 2)
        for s in range(steps + 1):
            t = s / steps
            x = int(round(x1 + t * (x2 - x1)))
            y = int(round(y1 + t * (y2 - y1)))
            self.disc(x, y, r, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - self.text_width(s, scale) // 2, y, s, scale, c)


def dome(cv, cx, base_y, rw, rh, c):
    pts = []
    for k in range(0, 25):
        a = math.pi * k / 24.0
        pts.append((int(cx + rw * math.cos(a)),
                    int(base_y - rh * math.sin(a))))
    pts.append((cx + rw, base_y))
    pts.append((cx - rw, base_y))
    cv.polygon(pts, c)


def icon_buffett(cv, px, iy):
    cv.disc(px + 88, iy + 78, 58, (201, 154, 46))
    cv.disc(px + 88, iy + 78, 48, (245, 197, 66))
    cv.text_center(px + 88, iy + 46, "$", 9, NAVY)
    cv.rect(px + 196, iy + 118, 20, 34, GREEN)
    cv.rect(px + 222, iy + 96, 20, 56, GREEN)
    cv.rect(px + 248, iy + 70, 20, 82, GREEN)
    cv.polygon([(px + 192, iy + 96), (px + 224, iy + 66),
                (px + 252, iy + 46), (px + 272, iy + 60),
                (px + 250, iy + 62), (px + 224, iy + 80),
                (px + 196, iy + 108)], (34, 90, 40))


def icon_caine(cv, px, iy):
    cv.rect(px + 48, iy + 34, 218, 20, (43, 43, 43))
    for hx in (px + 62, px + 110, px + 158, px + 206, px + 250):
        cv.rect(hx, iy + 38, 12, 12, CREAM)
    cv.rect(px + 48, iy + 62, 218, 84, (43, 43, 43))
    cv.rect(px + 48, iy + 62, 218, 8, (70, 70, 70))
    cv.disc(px + 157, iy + 104, 36, WHITE)
    cv.disc(px + 157, iy + 104, 27, NAVY)
    cv.disc(px + 157, iy + 104, 12, (120, 180, 220))
    cv.disc(px + 152, iy + 98, 4, WHITE)
    cv.rect(px + 232, iy + 78, 34, 20, (120, 120, 120))


def icon_kim(cv, px, iy):
    cv.disc(px + 66, iy + 26, 10, (200, 200, 200))
    cv.disc(px + 88, iy + 16, 13, (200, 200, 200))
    cv.disc(px + 112, iy + 26, 10, (200, 200, 200))
    cv.rect(px + 44, iy + 58, 226, 82, (30, 77, 59))
    cv.rect(px + 44, iy + 58, 226, 10, (46, 110, 84))
    cv.rect(px + 44, iy + 96, 226, 8, GOLD)
    for wx in (px + 60, px + 116, px + 172):
        cv.rect(wx, iy + 74, 40, 26, (220, 235, 245))
    cv.disc(px + 84, iy + 146, 14, INK)
    cv.disc(px + 157, iy + 146, 14, INK)
    cv.disc(px + 230, iy + 146, 14, INK)
    cv.line(px + 278, iy + 40, px + 278, iy + 96, INK, 4)
    cv.polygon([(px + 278, iy + 40), (px + 306, iy + 50),
                (px + 278, iy + 62)], RED)


def icon_epstein(cv, px, iy):
    cv.rect(px + 92, iy + 118, 130, 34, NAVY)
    cv.rect(px + 92, iy + 118, 130, 6, (120, 140, 170))
    for cx in (px + 112, px + 137, px + 162, px + 187):
        cv.rect(cx, iy + 76, 12, 42, NAVY)
    cv.rect(px + 104, iy + 66, 106, 10, NAVY)
    dome(cv, px + 157, iy + 66, 52, 40, NAVY)
    cv.rect(px + 153, iy + 16, 8, 12, NAVY)
    cv.polygon([(px + 157, iy + 8), (px + 179, iy + 16),
                (px + 157, iy + 24)], RED)
    cv.rect(px + 226, iy + 118, 56, 34, (245, 197, 66))
    cv.rect(px + 236, iy + 126, 36, 4, NAVY)
    cv.rect(px + 236, iy + 136, 36, 4, NAVY)
    cv.rect(px + 236, iy + 146, 24, 4, NAVY)


def icon_india(cv, px, iy):
    cv.polygon([(px + 62, iy + 66), (px + 252, iy + 66),
                (px + 157, iy + 26)], SAFFRON)
    cv.rect(px + 72, iy + 66, 170, 86, (250, 244, 224))
    cv.rect(px + 72, iy + 66, 170, 8, (120, 90, 60))
    for ax in (px + 88, px + 132, px + 176):
        cv.rect(ax, iy + 104, 26, 48, NAVY)
        cv.disc(ax + 13, iy + 104, 13, NAVY)
    cv.line(px + 248, iy + 30, px + 248, iy + 66, INK, 4)
    cv.rect(px + 248, iy + 30, 30, 8, SAFFRON)
    cv.rect(px + 248, iy + 38, 30, 8, WHITE)
    cv.rect(px + 248, iy + 46, 30, 8, GREEN)
    cv.disc(px + 157, iy + 22, 6, NAVY)


def icon_kyiv(cv, px, iy):
    cv.rect(px + 52, iy + 66, 62, 86, (51, 86, 107))
    cv.rect(px + 126, iy + 40, 62, 112, (35, 62, 84))
    cv.rect(px + 200, iy + 82, 62, 70, (51, 86, 107))
    for bx, by, bh in ((px + 52, iy + 66, 86), (px + 126, iy + 40, 112),
                       (px + 200, iy + 82, 70)):
        for wy in range(by + 14, by + bh - 8, 22):
            for wx in (bx + 12, bx + 34):
                cv.rect(wx, wy, 10, 12, (255, 220, 120))
    cv.polygon([(px + 150, iy + 44), (px + 158, iy + 66),
                (px + 148, iy + 84), (px + 160, iy + 104),
                (px + 150, iy + 128), (px + 158, iy + 150),
                (px + 150, iy + 152), (px + 142, iy + 128),
                (px + 152, iy + 104), (px + 140, iy + 84),
                (px + 150, iy + 66), (px + 142, iy + 44)], INK)
    cv.polygon([(px + 157, iy + 8), (px + 172, iy + 30),
                (px + 182, iy + 22), (px + 176, iy + 44),
                (px + 157, iy + 52), (px + 138, iy + 44),
                (px + 132, iy + 22), (px + 142, iy + 30)],
               (240, 120, 30))
    cv.disc(px + 157, iy + 34, 7, (255, 200, 60))


PANELS = [
    ("USA - BUSINESS", (201, 154, 46), (255, 243, 214), "BUFFETT DIES", "AT 96",
     ("TRIBUTES POUR IN FOR", "THE ORACLE OF OMAHA"), icon_buffett),
    ("BRITAIN - FILM", (142, 43, 43), (251, 233, 231), "CAINE DIES", "AT 93",
     ("TWO-TIME OSCAR WINNER", "STAR OF ALFIE AND ZULU"), icon_caine),
    ("ASIA - DIPLOMACY", RED, (253, 236, 236), "KIM IN BEIJING", None,
     ("FIRST STATE VISIT BY A", "NORTH KOREAN LEADER", "IN 44 YEARS"),
     icon_kim),
    ("USA - POLITICS", NAVY, SKY, "EPSTEIN FILES", "BILL PASSES",
     ("SENATE PASSES BILL", "UNANIMOUSLY; NOW WITH", "PRESIDENT TRUMP"),
     icon_epstein),
    ("INDIA - POLITICS", SAFFRON, (253, 240, 224), "INDIA VOTES", "BIGGER HOUSE",
     ("LOK SABHA TO GROW TO", "850 SEATS; 33% FOR WOMEN"), icon_india),
    ("UKRAINE - WAR", TEAL, (230, 240, 238), "KYIV UNDER FIRE", None,
     ("GERMAN EMBASSY DAMAGED;", "25 KILLED IN STRIKES"), icon_kyiv),
]


def draw_panel(cv, px, py, panel):
    tag, accent, tint, title1, title2, facts, icon = panel
    pw, ph = 314, 380
    cv.rect(px, py, pw, ph, WHITE)
    cv.rect(px, py, pw, 3, BORDER)
    cv.rect(px, py + ph - 3, pw, 3, BORDER)
    cv.rect(px, py, 3, ph, BORDER)
    cv.rect(px + pw - 3, py, 3, ph, BORDER)
    cv.rect(px, py, pw, 12, accent)
    cv.rect(px + 16, py + 28, 12, 12, accent)
    cv.text(px + 34, py + 26, tag, 2, accent)
    cv.rect(px + 10, py + 52, pw - 20, 152, tint)
    icon(cv, px, py + 52)
    ty = py + 216
    cv.text_center(px + pw // 2, ty, title1, 3, INK)
    if title2:
        cv.text_center(px + pw // 2, ty + 28, title2, 3, INK)
        fy = ty + 66
    else:
        fy = ty + 38
    for line in facts:
        cv.text_center(px + pw // 2, fy, line, 2, MUTED)
        fy += 26


def render():
    cv = Canvas(W, H, CREAM)
    # Header
    cv.rect(0, 0, W, 168, NAVY)
    cv.text_center(W // 2, 20, "WORLD NEWS", 3, GOLD)
    cv.text_center(W // 2, 56, "THURSDAY, 3 DECEMBER 2026", 5, WHITE)
    cv.text_center(W // 2, 116, "SIX STORIES FROM AROUND THE GLOBE", 2, (200, 210, 225))
    cv.rect(0, 160, W, 4, GOLD)
    # Grid: 3 columns x 2 rows
    xs = (24, 355, 686)
    ys = (184, 580)
    for i, panel in enumerate(PANELS):
        draw_panel(cv, xs[i % 3], ys[i // 3], panel)
    # Footer
    cv.text_center(W // 2, 986, "3 DECEMBER 2026 - WORLD NEWS IN ONE PICTURE",
                   2, MUTED)
    return cv


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[y * stride:(y + 1) * stride])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output/entry.png"
    if out_dir.endswith(".png"):
        path = out_dir
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    else:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
    data = png_bytes(render())
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
