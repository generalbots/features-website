#!/usr/bin/env python3
"""Regenerate site/assets/og.png (1200x630) from the live totals."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DATA = json.loads((ROOT / "data/site.json").read_text())

W, H = 1200, 630
img = Image.new("RGB", (W, H), (5, 5, 5))
d = ImageDraw.Draw(img)
for x in range(0, W, 28):
    d.line([(x, 0), (x, H)], fill=(14, 14, 16))
for y in range(0, H, 28):
    d.line([(0, y), (W, y)], fill=(14, 14, 16))
for r in range(360, 0, -6):
    a = int(18 * (1 - r / 360))
    d.ellipse([120 - r, 80 - r, 120 + r, 80 + r], fill=(5 + a, 5 + a // 2, 5))
for i, c in enumerate([(255, 90, 31), (255, 211, 26), (47, 227, 58),
                       (26, 92, 255), (138, 43, 226)]):
    d.rectangle([int(i * W / 5), 0, int((i + 1) * W / 5), 5], fill=c)

logo = Image.open(SITE / "assets/gb-logo.png").convert("RGBA")
px = logo.load()
for y in range(logo.height):
    for x in range(logo.width):
        r, g, b, a = px[x, y]
        px[x, y] = (255, 255, 255, a) if a > 0 else (0, 0, 0, 0)
logo.thumbnail((520, 80))
img.paste(logo, (80, 60), logo)

bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
sans = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
mono = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
f = ImageFont.truetype(bold, 64)
fs = ImageFont.truetype(sans, 30)
fm = ImageFont.truetype(mono, 20)
t = DATA["totals"]
d.text((80, 190), "Every app. Every capability.", font=f, fill=(237, 237, 237))
d.text((80, 266), "Side by side.", font=f, fill=(242, 140, 40))
d.text((80, 368),
       f"{t['apps']} apps · {t['features']:,} documented capabilities · {t['advantages']} advantages",
       font=fs, fill=(181, 181, 189))
d.text((80, 420), "Source-backed parity tables with the best product in each category.",
       font=fs, fill=(133, 133, 143))
d.text((80, 520), "GENERALBOTS.ORG  /  FEATURES", font=fm, fill=(242, 140, 40))
d.rectangle([80, 500, 470, 502], fill=(242, 140, 40))
img.save(SITE / "assets" / "og.png", optimize=True)
print("og.png written")
