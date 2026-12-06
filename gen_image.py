#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024 PNG).

Written fresh in this session for make.fun bounty news-image-20261206.
All facts from news reported on 6 Dec 2026 (events of 5-6 Dec).
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 22)
NAVY = (26, 42, 74)
RED = (178, 34, 34)
GREY = (90, 88, 84)
LIGHT = (232, 227, 214)
GOLD = (196, 148, 44)

FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FD + name, size)

SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def wrap(text, f, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def para(text, f, x, y, width, fill=INK, leading=None):
    lh = leading or int(f.size * 1.32)
    for ln in wrap(text, f, width):
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y

def headline(text, f, x, y, width, fill=INK, leading=None):
    lh = leading or int(f.size * 1.12)
    for ln in wrap(text, f, width):
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y

def rule(x, y, w, color=INK, h=2):
    d.rectangle([x, y, x + w, y + h - 1], fill=color)

# ---------- masthead ----------
d.rectangle([0, 0, W, 118], fill=NAVY)
d.text((32, 26), "THE WORLD TODAY", font=SERIF_B(56), fill=(255, 255, 255))
d.text((32, 92), "WORLD NEWS  •  ONE DAY, ONE PAGE", font=SANS_B(17), fill=(200, 205, 220))
d.text((770, 30), "SUNDAY", font=SANS_B(28), fill=(255, 255, 255))
d.text((770, 64), "6 DEC 2026", font=SANS_B(28), fill=GOLD)
rule(0, 118, W, RED, 5)

# ---------- lead story: Fort Hood execution ----------
y = 140
d.text((32, y), "LEAD  •  UNITED STATES", font=SANS_B(18), fill=RED)
y += 28
y = headline("FORT HOOD GUNMAN EXECUTED BY FIRING SQUAD", SERIF_B(47), 32, y, 960, leading=52)
y += 6
y = para("Nidal Hasan, the former US Army major who shot dead 13 people at Fort Hood, "
         "Texas, in 2009, was executed by firing squad at the same base on Saturday "
         "\u2014 the first US military execution in decades.", SERIF(22), 32, y, 960)
y += 4
rule(32, y, 960, GREY, 1)
y += 16

# ---------- row 2: two stories ----------
col_w = 464
# left: China tunnel fire
x = 32
d.rectangle([x, y, x + col_w, y + 8], fill=RED)
d.text((x, y + 16), "CHINA", font=SANS_B(17), fill=RED)
yy = headline("TUNNEL FIRE KILLS 26 IN CHINA", SERIF_B(33), x, y + 40, col_w, leading=37)
yy += 4
# flame icon
fx, fy = x + 6, yy + 6
d.polygon([(fx, fy + 42), (fx + 14, fy + 8), (fx + 26, fy + 30), (fx + 38, fy), (fx + 52, fy + 42)], fill=(214, 90, 20))
d.polygon([(fx + 14, fy + 42), (fx + 26, fy + 18), (fx + 38, fy + 42)], fill=(240, 180, 40))
yy = para("A lorry caught fire inside an expressway tunnel in Fujian province on "
          "Friday evening. At least 26 people were killed, Chinese state media said.",
          SERIF(19), x + 66, yy + 2, col_w - 66)
# right: Pakistan mine
x = 528
d.rectangle([x, y, x + col_w, y + 8], fill=NAVY)
d.text((x, y + 16), "PAKISTAN", font=SANS_B(17), fill=NAVY)
yy2 = headline("8 KILLED IN ATTACK ON PAKISTAN MINE", SERIF_B(33), x, y + 40, col_w, leading=37)
yy2 += 4
# mountain/mine icon
mx, my = x + 6, yy2 + 6
d.polygon([(mx, my + 42), (mx + 26, my), (mx + 52, my + 42)], fill=(110, 100, 80))
d.rectangle([mx + 20, my + 22, mx + 32, my + 42], fill=(40, 40, 40))
yy2 = para("Militants stormed Barrick's Reko Diq copper-gold mine in Balochistan, "
           "taking hostages. Eight people were killed, among them Australian and "
           "South African nationals.", SERIF(19), x + 66, yy2 + 2, col_w - 66)
y = max(yy, yy2) + 12
rule(32, y, 960, GREY, 1)
y += 16

# ---------- row 3: three stories ----------
col3 = 304
gap = 24
stories = [
    ("THE GULF", NAVY, "US JET DOWN NEAR HORMUZ",
     "A US F-16 fighter crashed near the Strait of Hormuz on Friday. The pilot "
     "was rescued by a US drone boat off Oman as tensions with Iran rise."),
    ("UKRAINE", RED, "KYIV HIT; 600,000 RUSSIAN DEAD, SAYS MI6",
     "A Russian missile struck a Kyiv shopping centre, killing four. Britain's "
     "spy chief said more than 600,000 Russian troops have been killed since 2022."),
    ("WASHINGTON", NAVY, "BOLTON JAILED; WALTZ TO SPEAK FOR TRUMP",
     "Ex-national security adviser John Bolton was jailed for six months over "
     "classified material. Mike Waltz is named White House press secretary."),
]
for i, (kicker, color, head, body) in enumerate(stories):
    x = 32 + i * (col3 + gap)
    d.rectangle([x, y, x + col3, y + 6], fill=color)
    d.text((x, y + 14), kicker, font=SANS_B(16), fill=color)
    yy = headline(head, SERIF_B(27), x, y + 38, col3, leading=30)
    yy += 4
    yy = para(body, SERIF(18), x, yy, col3)
    if i == 0:
        y3 = yy
    y3 = max(y3, yy)
y = y3 + 12
rule(32, y, 960, GREY, 1)
y += 10

# ---------- bottom strip: markets + science ----------
d.rectangle([32, y, 992, y + 100], fill=NAVY)
d.text((52, y + 10), "MARKETS & SCIENCE", font=SANS_B(17), fill=GOLD)
yy = para("Bitcoin fell below $41,000 and US stocks slid Friday as AI and chip fears rattled markets.",
          SANS(17), 52, y + 34, 920, fill=(255, 255, 255))
yy = para("China's Tianwen-2 sampled asteroid Kamo'oalewa \u2014 the smallest body ever sampled.",
          SANS(17), 52, yy + 2, 920, fill=(220, 225, 235))
d.text((52, y + 78), "Compiled from reports published on Sunday 6 December 2026",
       font=SANS(13), fill=(160, 168, 185))

img.save("/tmp/news6.png", optimize=True)
print("saved", img.size)
import os
print("bytes:", os.path.getsize("/tmp/news6.png"))
