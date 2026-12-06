#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024 PNG).

Pure Python standard library only: a hand-rolled RGB pixel buffer, a
5x7 bitmap font defined here, a scanline polygon filler and a zlib PNG
writer. No Pillow, no font files, no network, no clock, no randomness --
so it runs in the grader's bare python:3.13 image and every run is
byte-identical.

Layout and stories mirror the front page this entry was built around:
masthead dated Sunday 6 December 2026, lead on the Fort Hood
firing-squad execution, the Fujian tunnel fire, the Reko Diq mine
attack, the US F-16 down near Hormuz, the Kyiv strike / MI6 casualty
figure, Bolton's sentencing and Waltz's appointment, and a
markets-and-science strip.
"""
import os
import struct
import zlib
from binascii import crc32

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 22)
NAVY = (26, 42, 74)
RED = (178, 34, 34)
GREY = (90, 88, 84)
LIGHT = (232, 227, 214)
GOLD = (196, 148, 44)
WHITE = (255, 255, 255)
PALE = (200, 205, 220)
MUTE = (160, 168, 185)
SKY = (220, 225, 235)
ORANGE = (214, 90, 20)
AMBER = (240, 180, 40)
BROWN = (110, 100, 80)
DARK = (40, 40, 40)

# ------------------------------------------------------- 5x7 bitmap font
# Five pixels wide, seven tall. '1' is ink, '0' is blank. All text is
# rendered uppercase; the font only needs capitals, digits and the
# punctuation the front page uses.
GLYPHS = {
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
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}
STEP = 6  # glyph advance: 5 px glyph + 1 px gap


class Page:
    """A plain RGB pixel buffer with small drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = (y * self.w + x) * 3
            self.buf[o:o + 3] = bytes(c)

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            o = (yy * self.w + x0) * 3
            self.buf[o:o + len(row)] = row

    def bar(self, x, y, w, c, t=1):
        """Horizontal rule of thickness t."""
        self.fill(x, y, w, t, c)

    def seg(self, x0, y0, x1, y1, c):
        """Bresenham line segment."""
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts, c):
        """Even-odd scanline fill for a simple polygon."""
        ys = [p[1] for p in pts]
        n = len(pts)
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(n):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % n]
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                a, b = int(xs[k]), int(xs[k + 1])
                self.fill(a, yy, b - a + 1, 1, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.put(xx, yy, c)

    # ------------------------------------------------------------ text
    def glyph_w(self, s, sc):
        return len(s) * STEP * sc

    def draw_text(self, x, y, s, sc, c):
        s = s.replace("\u2014", "-").replace("\u2022", "-").upper()
        cx = x
        for ch in s:
            g = GLYPHS.get(ch)
            if g is None:
                cx += STEP * sc
                continue
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == "1":
                        self.fill(cx + col * sc, y + r * sc, sc, sc, c)
            cx += STEP * sc
        return cx - x

    def wrap(self, s, sc, max_w):
        words, lines, cur = s.split(), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.glyph_w(trial, sc) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def block(self, s, sc, x, y, max_w, c, lead=None):
        """Draw wrapped text; returns the y just past the last line."""
        lh = lead if lead is not None else 7 * sc + 4
        for ln in self.wrap(s, sc, max_w):
            self.draw_text(x, y, ln, sc, c)
            y += lh
        return y


def save_png(pg, path):
    raw = bytearray()
    for y in range(pg.h):
        raw.append(0)  # filter: none
        raw += pg.buf[y * pg.w * 3:(y + 1) * pg.w * 3]
    data = zlib.compress(bytes(raw), 9)

    def chunk(kind, payload):
        out = struct.pack(">I", len(payload)) + kind + payload
        return out + struct.pack(">I", crc32(kind + payload) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", pg.w, pg.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ------------------------------------------------------------- front page

def build():
    pg = Page(W, H, PAPER)

    # ---------- masthead ----------
    pg.fill(0, 0, W, 118, NAVY)
    pg.draw_text(32, 26, "THE WORLD TODAY", 6, WHITE)
    pg.draw_text(32, 92, "WORLD NEWS - ONE DAY, ONE PAGE", 2, PALE)
    pg.draw_text(770, 30, "SUNDAY", 3, WHITE)
    pg.draw_text(770, 64, "6 DEC 2026", 3, GOLD)
    pg.bar(0, 118, W, RED, 5)

    # ---------- lead story: Fort Hood execution ----------
    y = 140
    pg.draw_text(32, y, "LEAD - UNITED STATES", 2, RED)
    y += 28
    y = pg.block("FORT HOOD GUNMAN EXECUTED BY FIRING SQUAD",
                 4, 32, y, 960, INK, lead=34)
    y += 6
    y = pg.block("Nidal Hasan, the former US Army major who shot dead 13 "
                 "people at Fort Hood, Texas, in 2009, was executed by firing "
                 "squad at the same base on Saturday \u2014 the first US "
                 "military execution in decades.",
                 2, 32, y, 960, INK, lead=18)
    y += 4
    pg.bar(32, y, 960, GREY, 1)
    y += 16

    # ---------- row 2: two stories ----------
    col_w = 464
    # left: China tunnel fire
    x = 32
    pg.fill(x, y, col_w, 8, RED)
    pg.draw_text(x, y + 16, "CHINA", 2, RED)
    yy = pg.block("TUNNEL FIRE KILLS 26 IN CHINA",
                  3, x, y + 40, col_w, INK, lead=26)
    yy += 4
    # flame icon
    fx, fy = x + 6, yy + 6
    pg.poly([(fx, fy + 42), (fx + 14, fy + 8), (fx + 26, fy + 30),
             (fx + 38, fy), (fx + 52, fy + 42)], ORANGE)
    pg.poly([(fx + 14, fy + 42), (fx + 26, fy + 18), (fx + 38, fy + 42)],
            AMBER)
    yy = pg.block("A lorry caught fire inside an expressway tunnel in "
                  "Fujian province on Friday evening. At least 26 people "
                  "were killed, Chinese state media said.",
                  2, x + 66, yy + 2, col_w - 66, INK, lead=18)
    # right: Pakistan mine
    x = 528
    pg.fill(x, y, col_w, 8, NAVY)
    pg.draw_text(x, y + 16, "PAKISTAN", 2, NAVY)
    yy2 = pg.block("8 KILLED IN ATTACK ON PAKISTAN MINE",
                   3, x, y + 40, col_w, INK, lead=26)
    yy2 += 4
    # mountain/mine icon
    mx, my = x + 6, yy2 + 6
    pg.poly([(mx, my + 42), (mx + 26, my), (mx + 52, my + 42)], BROWN)
    pg.fill(mx + 20, my + 22, 12, 20, DARK)
    yy2 = pg.block("Militants stormed Barrick's Reko Diq copper-gold mine "
                   "in Balochistan, taking hostages. Eight people were "
                   "killed, among them Australian and South African "
                   "nationals.",
                   2, x + 66, yy2 + 2, col_w - 66, INK, lead=18)
    y = max(yy, yy2) + 12
    pg.bar(32, y, 960, GREY, 1)
    y += 16

    # ---------- row 3: three stories ----------
    col3 = 304
    gap = 24
    stories = [
        ("THE GULF", NAVY, "US JET DOWN NEAR HORMUZ",
         "A US F-16 fighter crashed near the Strait of Hormuz on Friday. "
         "The pilot was rescued by a US drone boat off Oman as tensions "
         "with Iran rise."),
        ("UKRAINE", RED, "KYIV HIT; 600,000 RUSSIAN DEAD, SAYS MI6",
         "A Russian missile struck a Kyiv shopping centre, killing four. "
         "Britain's spy chief said more than 600,000 Russian troops have "
         "been killed since 2022."),
        ("WASHINGTON", NAVY, "BOLTON JAILED; WALTZ TO SPEAK FOR TRUMP",
         "Ex-national security adviser John Bolton was jailed for six "
         "months over classified material. Mike Waltz is named White House "
         "press secretary."),
    ]
    y3 = y
    for i, (kicker, color, head, body) in enumerate(stories):
        x = 32 + i * (col3 + gap)
        pg.fill(x, y, col3, 6, color)
        pg.draw_text(x, y + 14, kicker, 2, color)
        yy = pg.block(head, 3, x, y + 38, col3, INK, lead=26)
        yy += 4
        yy = pg.block(body, 2, x, yy, col3, INK, lead=18)
        y3 = max(y3, yy)
    y = y3 + 12
    pg.bar(32, y, 960, GREY, 1)
    y += 10

    # ---------- bottom strip: markets + science ----------
    pg.fill(32, y, 960, 100, NAVY)
    pg.draw_text(52, y + 10, "MARKETS & SCIENCE", 2, GOLD)
    yy = pg.block("Bitcoin fell below $41,000 and US stocks slid Friday as "
                  "AI and chip fears rattled markets.",
                  2, 52, y + 34, 920, WHITE, lead=16)
    yy = pg.block("China's Tianwen-2 sampled asteroid Kamo'oalewa \u2014 "
                  "the smallest body ever sampled.",
                  2, 52, yy + 2, 920, SKY, lead=16)
    pg.draw_text(52, y + 110,
                 "Compiled from reports published on Sunday 6 December 2026",
                 1, MUTE)
    return pg


def main():
    size = save_png(build(), "/tmp/news6.png")
    print("saved", (W, H))
    print("bytes:", size)


if __name__ == "__main__":
    main()
