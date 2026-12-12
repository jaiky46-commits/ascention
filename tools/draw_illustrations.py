"""Draws a set of bright, flat 'illustrated' scenes in code (no AI, no photos) for the
Puratasi video — the user asked for new, illustrated, lively images (2026-10-01).
Each scene is drawn at 2304x1296 (landscape film canvas) and 1296x2304 (Shorts).

    .venv\\Scripts\\python tools\\draw_illustrations.py
Writes output/Puratasi illustrations/drawn/<name>_h.png and <name>_v.png
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = "output/Puratasi illustrations/drawn"
SAFFRON, GOLD, DEEP, PLUM, CREAM = (232, 112, 30), (246, 196, 72), (28, 18, 52), (86, 34, 84), (255, 243, 214)


def grad(w, h, stops, horizontal=False):
    """Linear gradient through colour stops [(pos 0..1, (r,g,b)), ...]."""
    n = w if horizontal else h
    t = np.linspace(0, 1, n)
    ch = []
    for c in range(3):
        ch.append(np.interp(t, [s[0] for s in stops], [s[1][c] for s in stops]))
    line = np.stack(ch, axis=1).astype(np.uint8)
    arr = np.tile(line[None, :, :], (h, 1, 1)) if horizontal else np.tile(line[:, None, :], (1, w, 1))
    return Image.fromarray(arr, "RGB")


def glow(img, xy, r, color, strength=1.0):
    """Additive soft radial glow."""
    w, h = img.size
    layer = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(12, 0, -1):
        rr = r * i / 12
        a = strength * (1 - i / 13) ** 1.6
        d.ellipse([xy[0] - rr, xy[1] - rr, xy[0] + rr, xy[1] + rr],
                  fill=tuple(int(c * a) for c in color))
    layer = layer.filter(ImageFilter.GaussianBlur(r / 6))
    return Image.fromarray(np.clip(np.asarray(img, np.int16) + np.asarray(layer, np.int16), 0, 255).astype(np.uint8))


def bokeh(img, n, colors, rmin, rmax, seed=1, alpha=70):
    rnd = random.Random(seed)
    w, h = img.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        r = rnd.uniform(rmin, rmax) * w / 2304
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        c = rnd.choice(colors)
        d.ellipse([x - r, y - r, x + r, y + r], fill=c + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(4))
    img = img.convert("RGBA")
    img.alpha_composite(layer)
    return img.convert("RGB")


def flame(d, cx, cy, s):
    d.ellipse([cx - 9 * s, cy - 30 * s, cx + 9 * s, cy + 4 * s], fill=(255, 170, 40))
    d.polygon([(cx - 9 * s, cy - 10 * s), (cx, cy - 46 * s), (cx + 9 * s, cy - 10 * s)], fill=(255, 170, 40))
    d.ellipse([cx - 5 * s, cy - 22 * s, cx + 5 * s, cy + 2 * s], fill=(255, 240, 180))


def hills(w, h, night=False):
    sky = [(0, (40, 30, 90)), (0.45, (120, 60, 120)), (0.75, (240, 130, 60)), (1, (255, 200, 110))] if not night else \
          [(0, (8, 6, 28)), (0.6, (30, 22, 70)), (1, (70, 40, 90))]
    img = grad(w, h, sky)
    d = ImageDraw.Draw(img)
    sun = (w * 0.62, h * 0.55)
    if night:
        rnd = random.Random(4)
        for _ in range(260):
            x, y, r = rnd.uniform(0, w), rnd.uniform(0, h * 0.6), rnd.uniform(1, 3)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220))
        img = glow(img, (w * 0.2, h * 0.18), h * 0.12, (230, 230, 255), 0.9)
        d = ImageDraw.Draw(img)
        d.ellipse([w * 0.2 - h * 0.05, h * 0.18 - h * 0.05, w * 0.2 + h * 0.05, h * 0.18 + h * 0.05], fill=(250, 248, 230))
    else:
        img = glow(img, sun, h * 0.45, (255, 200, 120), 1.0)
        d = ImageDraw.Draw(img)
        d.ellipse([sun[0] - h * 0.09, sun[1] - h * 0.09, sun[0] + h * 0.09, sun[1] + h * 0.09], fill=(255, 236, 170))
    shades = [(90, 50, 110), (75, 40, 95), (60, 32, 80), (48, 25, 66), (38, 20, 55), (30, 16, 46), (22, 12, 36)]
    if night:
        shades = [(int(r * 0.45), int(g * 0.45), int(b * 0.6)) for r, g, b in shades]
    for i, col in enumerate(shades):  # seven hills
        base = h * (0.52 + i * 0.065)
        pts = [(0, h)]
        for x in range(0, w + 40, 40):
            y = base - math.sin(x / w * math.pi * (1.3 + i * 0.35) + i) * h * 0.07 - math.sin(x / w * 9 + i * 2) * h * 0.012
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col)
        if i == 2:  # temple on the third ridge
            tx, ty = w * 0.5, base - math.sin(0.5 * math.pi * (1.3 + i * 0.35) + i) * h * 0.07
            for k, (bw, bh) in enumerate([(0.09, 0.03), (0.075, 0.03), (0.06, 0.03), (0.045, 0.03), (0.03, 0.03)]):
                y0 = ty - (k + 1) * h * bh
                d.rectangle([tx - w * bw / 2, y0, tx + w * bw / 2, y0 + h * bh], fill=(240, 196, 90) if night else col)
            d.polygon([(tx - w * 0.012, ty - h * 0.15), (tx, ty - h * 0.19), (tx + w * 0.012, ty - h * 0.15)],
                      fill=(240, 196, 90) if night else col)
            if night:
                img = glow(img, (tx, ty - h * 0.08), h * 0.18, (255, 190, 80), 0.9)
                d = ImageDraw.Draw(img)
    if not night:
        for k in range(6):  # birds
            bx, by = w * (0.3 + k * 0.05), h * (0.25 + (k % 3) * 0.03)
            d.line([(bx - 14, by), (bx, by + 6), (bx + 14, by)], fill=(60, 30, 70), width=3)
    return img


def lamps(w, h, single=False):
    img = grad(w, h, [(0, (30, 12, 8)), (0.7, (70, 25, 10)), (1, (110, 45, 15))])
    img = bokeh(img, 70, [(255, 170, 60), (255, 120, 40), (255, 220, 120)], 10, 60, seed=7, alpha=60)
    d = ImageDraw.Draw(img)
    pos = [(w * 0.5, h * 0.62)] if single else [(w * (0.12 + i * 0.152), h * (0.70 if i % 2 else 0.64)) for i in range(6)]
    s = (h / 1296) * (3.2 if single else 1.6)
    for x, y in pos:
        img = glow(img, (x, y - 40 * s), 160 * s, (255, 160, 60), 0.9)
        d = ImageDraw.Draw(img)
        if single:  # maavilakku: a cone of rice flour with a ghee well
            d.polygon([(x - 120 * s, y + 60 * s), (x - 70 * s, y - 10 * s), (x + 70 * s, y - 10 * s), (x + 120 * s, y + 60 * s)], fill=(236, 214, 170))
            d.ellipse([x - 70 * s, y - 28 * s, x + 70 * s, y + 8 * s], fill=(214, 184, 130))
            d.ellipse([x - 45 * s, y - 20 * s, x + 45 * s, y], fill=(250, 210, 90))
            d.ellipse([x - 140 * s, y + 40 * s, x + 140 * s, y + 90 * s], fill=(180, 60, 40))  # plate
            d.polygon([(x - 120 * s, y + 60 * s), (x - 70 * s, y - 10 * s), (x + 70 * s, y - 10 * s), (x + 120 * s, y + 60 * s)], fill=(236, 214, 170))
            flame(d, x, y - 12 * s, s)
        else:  # clay diya
            d.pieslice([x - 60 * s, y - 40 * s, x + 60 * s, y + 40 * s], 0, 180, fill=(190, 90, 40))
            d.ellipse([x - 60 * s, y - 14 * s, x + 60 * s, y + 6 * s], fill=(150, 60, 25))
            flame(d, x + 30 * s, y - 8 * s, s)
    return img


def namam(w, h):
    img = grad(w, h, [(0, (250, 150, 40)), (1, (200, 70, 20))])
    img = glow(img, (w / 2, h / 2), h * 0.5, (255, 220, 120), 0.7)
    d = ImageDraw.Draw(img)
    cx, cy, s = w / 2, h * 0.52, h / 1296
    # Thiruman (namam): white U + red srichurnam line
    d.rounded_rectangle([cx - 150 * s, cy - 330 * s, cx - 95 * s, cy + 200 * s], 25 * s, fill=CREAM)
    d.rounded_rectangle([cx + 95 * s, cy - 330 * s, cx + 150 * s, cy + 200 * s], 25 * s, fill=CREAM)
    d.pieslice([cx - 150 * s, cy + 100 * s, cx + 150 * s, cy + 300 * s], 0, 180, fill=CREAM)
    d.rounded_rectangle([cx - 22 * s, cy - 330 * s, cx + 22 * s, cy + 210 * s], 20 * s, fill=(210, 20, 30))
    for side in (-1, 1):  # conch (left) and chakra (right)
        ox = cx + side * 520 * s
        if side < 0:
            d.ellipse([ox - 90 * s, cy - 120 * s, ox + 90 * s, cy + 120 * s], fill=CREAM)
            for k in range(4):
                d.arc([ox - (70 - k * 15) * s, cy - (100 - k * 20) * s, ox + (70 - k * 15) * s, cy + (100 - k * 20) * s], 200, 340, fill=(200, 120, 60), width=int(6 * s))
        else:
            d.ellipse([ox - 120 * s, cy - 120 * s, ox + 120 * s, cy + 120 * s], outline=GOLD, width=int(22 * s))
            for k in range(12):
                a = k * math.pi / 6
                d.line([(ox, cy), (ox + math.cos(a) * 110 * s, cy + math.sin(a) * 110 * s)], fill=GOLD, width=int(8 * s))
            d.ellipse([ox - 25 * s, cy - 25 * s, ox + 25 * s, cy + 25 * s], fill=GOLD)
    return bokeh(img, 40, [(255, 240, 200)], 6, 18, seed=3, alpha=90)


def tulasi(w, h):
    img = grad(w, h, [(0, (250, 220, 150)), (1, (240, 150, 80))])
    img = glow(img, (w * 0.5, h * 0.3), h * 0.5, (255, 255, 220), 0.6)
    d = ImageDraw.Draw(img)
    cx, base, s = w / 2, h * 0.92, h / 1296
    d.rectangle([cx - 230 * s, base - 380 * s, cx + 230 * s, base], fill=(205, 90, 60))  # maadam
    d.rectangle([cx - 260 * s, base - 410 * s, cx + 260 * s, base - 360 * s], fill=(230, 120, 70))
    for k in range(5):
        d.ellipse([cx - 200 * s + k * 100 * s - 22 * s, base - 230 * s, cx - 200 * s + k * 100 * s + 22 * s, base - 186 * s], fill=CREAM)
    rnd = random.Random(9)
    for _ in range(420):  # leaves
        ang, rr = rnd.uniform(-math.pi, 0), rnd.uniform(0, 330) * s
        x, y = cx + math.cos(ang) * rr * 1.1, base - 420 * s + math.sin(ang) * rr * 1.4
        col = rnd.choice([(40, 120, 50), (60, 150, 60), (30, 100, 40), (90, 170, 70)])
        d.ellipse([x - 18 * s, y - 10 * s, x + 18 * s, y + 10 * s], fill=col)
    for _ in range(40):
        x, y = cx + rnd.uniform(-260, 260) * s, base - rnd.uniform(500, 860) * s
        d.ellipse([x - 7 * s, y - 7 * s, x + 7 * s, y + 7 * s], fill=(120, 60, 130))
    return img


def lotus(w, h):
    img = grad(w, h, [(0, (40, 90, 120)), (1, (20, 50, 80))])
    img = glow(img, (w / 2, h * 0.55), h * 0.45, (255, 180, 200), 0.5)
    d = ImageDraw.Draw(img)
    cx, cy, s = w / 2, h * 0.58, h / 1296
    for k in range(6):
        d.ellipse([cx - (300 + k * 90) * s, cy + (60 + k * 30) * s, cx + (300 + k * 90) * s, cy + (110 + k * 34) * s], outline=(120, 180, 200), width=3)
    for side in (-1, 1):
        d.ellipse([cx + side * 420 * s - 160 * s, cy + 40 * s, cx + side * 420 * s + 160 * s, cy + 120 * s], fill=(50, 130, 70))
    petals = [(0, 1.0), (-35, 0.9), (35, 0.9), (-70, 0.75), (70, 0.75)]
    for ang, sc in petals:
        a = math.radians(ang)
        tip = (cx + math.sin(a) * 300 * s * sc, cy - math.cos(a) * 300 * s * sc)
        left = (cx + math.sin(a - 0.5) * 120 * s, cy - math.cos(a - 0.5) * 120 * s + 40 * s)
        right = (cx + math.sin(a + 0.5) * 120 * s, cy - math.cos(a + 0.5) * 120 * s + 40 * s)
        d.polygon([left, tip, right, (cx, cy + 40 * s)], fill=(245, 140, 170))
        d.line([(cx, cy + 30 * s), tip], fill=(255, 200, 215), width=4)
    d.ellipse([cx - 50 * s, cy - 20 * s, cx + 50 * s, cy + 40 * s], fill=GOLD)
    return bokeh(img, 50, [(255, 220, 240), (200, 240, 255)], 8, 26, seed=5, alpha=80)


def clouds(w, h):
    img = grad(w, h, [(0, (70, 80, 110)), (0.6, (130, 140, 160)), (1, (90, 150, 90))])
    d = ImageDraw.Draw(img)
    rnd = random.Random(2)
    for row in range(3):
        for _ in range(14):
            x, y = rnd.uniform(-100, w + 100), h * (0.08 + row * 0.13) + rnd.uniform(-40, 40)
            r = rnd.uniform(90, 200) * h / 1296
            c = 110 + row * 25
            d.ellipse([x - r * 1.6, y - r, x + r * 1.6, y + r], fill=(c, c + 8, c + 25))
    img = img.filter(ImageFilter.GaussianBlur(3))
    d = ImageDraw.Draw(img)
    for _ in range(600):  # rain
        x, y = rnd.uniform(0, w), rnd.uniform(h * 0.3, h)
        d.line([(x, y), (x - 10, y + 40)], fill=(200, 215, 235), width=2)
    for k in range(12):  # paddy field rows
        y = h * 0.82 + k * h * 0.016
        d.line([(0, y), (w, y)], fill=(60 + k * 6, 140, 60), width=6)
    return img


def meal(w, h):
    img = grad(w, h, [(0, (120, 70, 40)), (1, (80, 40, 25))])
    d = ImageDraw.Draw(img)
    cx, cy, s = w / 2, h / 2, h / 1296
    d.ellipse([cx - 900 * s, cy - 420 * s, cx + 900 * s, cy + 420 * s], fill=(40, 140, 60))
    d.line([(cx - 880 * s, cy), (cx + 880 * s, cy)], fill=(80, 180, 90), width=int(10 * s))
    items = [((-500, -120), 120, (250, 200, 70)), ((-220, 160), 130, (250, 248, 238)), ((60, -160), 110, (205, 120, 60)),
             ((330, 120), 100, (240, 230, 200)), ((560, -80), 90, (180, 110, 60)), ((-40, 120), 70, (230, 160, 70)),
             ((-680, 160), 70, (250, 230, 120))]
    for (dx, dy), r, col in items:
        x, y = cx + dx * s, cy + dy * s
        d.ellipse([x - r * s, y - r * 0.8 * s, x + r * s, y + r * 0.8 * s], fill=col)
    x, y = cx + 560 * s, cy - 80 * s  # vada hole
    d.ellipse([x - 25 * s, y - 20 * s, x + 25 * s, y + 20 * s], fill=(40, 140, 60))
    return bokeh(img, 30, [(255, 220, 160)], 8, 20, seed=8, alpha=70)


def potter(w, h):
    img = grad(w, h, [(0, (250, 170, 90)), (0.7, (200, 90, 50)), (1, (120, 50, 30))])
    img = glow(img, (w * 0.75, h * 0.35), h * 0.35, (255, 220, 150), 0.8)
    d = ImageDraw.Draw(img)
    s = h / 1296
    gx, gy = w * 0.42, h * 0.78
    d.ellipse([gx - 260 * s, gy - 40 * s, gx + 260 * s, gy + 40 * s], fill=(80, 40, 25))  # wheel
    d.polygon([(gx - 90 * s, gy - 30 * s), (gx - 120 * s, gy - 230 * s), (gx - 60 * s, gy - 300 * s),
               (gx + 60 * s, gy - 300 * s), (gx + 120 * s, gy - 230 * s), (gx + 90 * s, gy - 30 * s)], fill=(170, 85, 45))
    px = gx - 420 * s  # potter silhouette
    d.ellipse([px - 60 * s, gy - 520 * s, px + 60 * s, gy - 400 * s], fill=(50, 25, 25))
    d.polygon([(px - 110 * s, gy - 400 * s), (px + 110 * s, gy - 400 * s), (px + 160 * s, gy - 60 * s), (px - 150 * s, gy - 60 * s)], fill=(50, 25, 25))
    d.line([(px + 80 * s, gy - 330 * s), (gx - 110 * s, gy - 200 * s)], fill=(50, 25, 25), width=int(36 * s))
    for k in range(5):  # clay flowers
        fx, fy = w * (0.62 + k * 0.07), h * 0.84
        for p in range(8):
            a = p * math.pi / 4
            d.ellipse([fx + math.cos(a) * 30 * s - 20 * s, fy + math.sin(a) * 30 * s - 20 * s,
                       fx + math.cos(a) * 30 * s + 20 * s, fy + math.sin(a) * 30 * s + 20 * s], fill=(190, 100, 60))
        d.ellipse([fx - 18 * s, fy - 18 * s, fx + 18 * s, fy + 18 * s], fill=(150, 70, 40))
    return img


def hundi(w, h):
    img = grad(w, h, [(0, (60, 20, 40)), (1, (140, 50, 30))])
    img = glow(img, (w / 2, h * 0.45), h * 0.5, (255, 200, 90), 0.8)
    d = ImageDraw.Draw(img)
    cx, s = w / 2, h / 1296
    d.rounded_rectangle([cx - 300 * s, h * 0.45, cx + 300 * s, h * 0.9], 30 * s, fill=(220, 170, 60))
    d.rectangle([cx - 120 * s, h * 0.45 - 10 * s, cx + 120 * s, h * 0.45 + 18 * s], fill=(90, 50, 20))
    rnd = random.Random(12)
    for _ in range(26):
        x, y, r = cx + rnd.uniform(-280, 280) * s, rnd.uniform(h * 0.05, h * 0.42), rnd.uniform(18, 34) * s
        d.ellipse([x - r, y - r * 0.4, x + r, y + r * 0.4], fill=(250, 210, 90), outline=(200, 150, 40), width=3)
    return bokeh(img, 40, [(255, 230, 150)], 6, 20, seed=2, alpha=90)


def garland(w, h):
    img = grad(w, h, [(0, (120, 20, 40)), (1, (60, 10, 30))])
    d = ImageDraw.Draw(img)
    s = h / 1296
    for row in range(4):
        for k in range(160):
            t = k / 159
            x = t * w
            y = h * (0.15 + row * 0.22) + math.sin(t * math.pi) * h * 0.12
            col = [CREAM, (250, 170, 30), CREAM, (250, 120, 20)][row]
            d.ellipse([x - 16 * s, y - 16 * s, x + 16 * s, y + 16 * s], fill=col)
    return bokeh(img, 50, [(255, 220, 180)], 6, 20, seed=6, alpha=60)


def kanni(w, h):
    img = grad(w, h, [(0, (6, 8, 30)), (1, (40, 20, 70))])
    d = ImageDraw.Draw(img)
    rnd = random.Random(1)
    for _ in range(300):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(1, 2.6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 230, 255))
    pts = [(0.30, 0.30), (0.40, 0.36), (0.48, 0.30), (0.55, 0.42), (0.50, 0.55), (0.62, 0.60), (0.70, 0.52), (0.42, 0.62)]
    P = [(x * w, y * h) for x, y in pts]
    d.line(P[:7], fill=(250, 210, 120), width=3)
    d.line([P[4], P[7]], fill=(250, 210, 120), width=3)
    for x, y in P:
        img = glow(img, (x, y), h * 0.03, (255, 230, 160), 1.0)
    img = glow(img, (w * 0.82, h * 0.25), h * 0.2, (255, 170, 60), 1.0)
    d = ImageDraw.Draw(img)
    d.ellipse([w * 0.82 - h * 0.06, h * 0.25 - h * 0.06, w * 0.82 + h * 0.06, h * 0.25 + h * 0.06], fill=(255, 220, 140))
    return img


def pooja(w, h):
    img = grad(w, h, [(0, (90, 30, 30)), (1, (40, 15, 15))])
    d = ImageDraw.Draw(img)
    s = h / 1296
    cx = w / 2
    d.rectangle([cx - 500 * s, h * 0.70, cx + 500 * s, h * 0.74], fill=(150, 90, 50))  # shelf
    d.rounded_rectangle([cx - 200 * s, h * 0.18, cx + 200 * s, h * 0.70], 20 * s, outline=GOLD, width=int(14 * s), fill=(60, 25, 30))
    d.pieslice([cx - 200 * s, h * 0.08, cx + 200 * s, h * 0.30], 180, 360, fill=GOLD)  # arch
    # namam inside frame
    d.rounded_rectangle([cx - 60 * s, h * 0.30, cx - 35 * s, h * 0.55], 10 * s, fill=CREAM)
    d.rounded_rectangle([cx + 35 * s, h * 0.30, cx + 60 * s, h * 0.55], 10 * s, fill=CREAM)
    d.pieslice([cx - 60 * s, h * 0.50, cx + 60 * s, h * 0.60], 0, 180, fill=CREAM)
    d.rounded_rectangle([cx - 9 * s, h * 0.30, cx + 9 * s, h * 0.56], 8 * s, fill=(210, 20, 30))
    for side in (-1, 1):
        x = cx + side * 360 * s
        img = glow(img, (x, h * 0.62), 140 * s, (255, 160, 60), 0.9)
        d = ImageDraw.Draw(img)
        d.pieslice([x - 50 * s, h * 0.66, x + 50 * s, h * 0.72], 0, 180, fill=(220, 170, 60))
        flame(d, x, h * 0.67, 1.3 * s)
    for k in range(60):  # marigold border on the frame
        t = k / 59
        y = h * 0.18 + t * h * 0.52
        for x in (cx - 215 * s, cx + 215 * s):
            d.ellipse([x - 14 * s, y - 14 * s, x + 14 * s, y + 14 * s], fill=(250, 150 if k % 2 else 190, 20))
    return img


def garuda(w, h):
    img = grad(w, h, [(0, (250, 180, 80)), (0.6, (230, 110, 50)), (1, (150, 50, 60))])
    img = glow(img, (w / 2, h * 0.45), h * 0.55, (255, 230, 150), 0.9)
    d = ImageDraw.Draw(img)
    cx, cy, s = w / 2, h * 0.5, h / 1296
    for side in (-1, 1):  # layered golden wings
        for k in range(7):
            L = (620 - k * 70) * s
            ang = math.radians(-12 - k * 9)
            tip = (cx + side * L * math.cos(ang), cy + L * math.sin(ang))
            d.polygon([(cx + side * 40 * s, cy - 20 * s), tip, (cx + side * (L * 0.8) * math.cos(ang + 0.18), cy + L * 0.8 * math.sin(ang + 0.18) + 50 * s)],
                      fill=(255 - k * 10, 200 - k * 14, 70 + k * 6))
    d.ellipse([cx - 70 * s, cy - 120 * s, cx + 70 * s, cy + 160 * s], fill=(250, 210, 90))
    d.ellipse([cx - 45 * s, cy - 210 * s, cx + 45 * s, cy - 110 * s], fill=(250, 220, 120))
    d.polygon([(cx - 15 * s, cy - 160 * s), (cx + 40 * s, cy - 150 * s), (cx - 5 * s, cy - 130 * s)], fill=(220, 120, 40))
    return bokeh(img, 50, [(255, 240, 200)], 6, 22, seed=11, alpha=90)


def kolam(w, h):
    img = grad(w, h, [(0, (60, 30, 30)), (1, (35, 15, 20))])
    d = ImageDraw.Draw(img)
    cx, cy, s = w / 2, h / 2, h / 1296
    cols = [(255, 120, 40), (250, 200, 60), (230, 60, 110), (80, 180, 220), (120, 200, 90)]
    for ring in range(7, 0, -1):
        r = ring * 70 * s
        for k in range(ring * 8):
            a = k * 2 * math.pi / (ring * 8)
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
            pr = 26 * s
            d.ellipse([x - pr, y - pr, x + pr, y + pr], fill=cols[ring % len(cols)])
    for k in range(8):
        a = k * math.pi / 4
        d.line([(cx, cy), (cx + math.cos(a) * 520 * s, cy + math.sin(a) * 520 * s)], fill=CREAM, width=int(6 * s))
    d.ellipse([cx - 60 * s, cy - 60 * s, cx + 60 * s, cy + 60 * s], fill=CREAM)
    return glow(img, (cx, cy), h * 0.5, (120, 60, 30), 0.5)


def procession(w, h):
    img = grad(w, h, [(0, (12, 10, 40)), (0.7, (50, 25, 70)), (1, (90, 40, 40))])
    d = ImageDraw.Draw(img)
    s = h / 1296
    cx, base = w * 0.5, h * 0.78
    img = glow(img, (cx, base - 330 * s), 520 * s, (255, 170, 60), 1.0)
    d = ImageDraw.Draw(img)
    for k, (bw, bh) in enumerate([(380, 70), (320, 80), (260, 90), (200, 90), (130, 90)]):  # lit chariot tiers
        y = base - 120 * s - sum(x[1] for x in [(380, 70), (320, 80), (260, 90), (200, 90), (130, 90)][:k + 1]) * s
        d.rectangle([cx - bw * s / 2, y, cx + bw * s / 2, y + bh * s], fill=(240, 170 + k * 12, 60), outline=(255, 240, 180), width=3)
    d.polygon([(cx - 40 * s, base - 530 * s), (cx, base - 640 * s), (cx + 40 * s, base - 530 * s)], fill=(250, 220, 120))
    for side in (-1, 1):
        d.ellipse([cx + side * 150 * s - 70 * s, base - 140 * s, cx + side * 150 * s + 70 * s, base], fill=(70, 35, 20), outline=GOLD, width=6)
    rnd = random.Random(21)
    for _ in range(140):  # crowd silhouettes
        x, hh = rnd.uniform(0, w), rnd.uniform(120, 220) * s
        d.ellipse([x - 22 * s, h - hh - 40 * s, x + 22 * s, h - hh + 4 * s], fill=(18, 10, 22))
        d.rectangle([x - 30 * s, h - hh, x + 30 * s, h], fill=(18, 10, 22))
    for k in range(40):  # string lights
        t = k / 39
        x, y = t * w, h * 0.12 + math.sin(t * math.pi) * h * 0.1
        img = glow(img, (x, y), 30 * s, (255, 200, 90), 0.8)
    return img


def wedding(w, h):
    img = grad(w, h, [(0, (150, 20, 50)), (1, (80, 10, 30))])
    img = glow(img, (w / 2, h * 0.45), h * 0.55, (255, 180, 120), 0.7)
    d = ImageDraw.Draw(img)
    cx, s = w / 2, h / 1296
    for side in (-1, 1):  # mandapam pillars
        x = cx + side * 520 * s
        d.rectangle([x - 40 * s, h * 0.18, x + 40 * s, h * 0.92], fill=(240, 190, 80))
        for k in range(6):
            d.rectangle([x - 55 * s, h * (0.25 + k * 0.11), x + 55 * s, h * (0.25 + k * 0.11) + 18 * s], fill=(200, 140, 50))
    d.rectangle([cx - 600 * s, h * 0.12, cx + 600 * s, h * 0.19], fill=(250, 200, 90))
    for k in range(80):  # hanging garlands
        t = k / 79
        x = cx - 560 * s + t * 1120 * s
        y = h * 0.22 + math.sin(t * math.pi) * h * 0.14
        d.ellipse([x - 13 * s, y - 13 * s, x + 13 * s, y + 13 * s], fill=CREAM if k % 3 else (250, 150, 30))
    for side in (-1, 1):  # two exchanged garlands (varamala)
        ox = cx + side * 150 * s
        d.ellipse([ox - 120 * s, h * 0.45, ox + 120 * s, h * 0.80], outline=(250, 160, 40), width=int(26 * s))
        d.ellipse([ox - 120 * s, h * 0.45, ox + 120 * s, h * 0.80], outline=CREAM, width=int(8 * s))
    img = glow(img, (cx, h * 0.86), 200 * s, (255, 170, 60), 0.9)
    d = ImageDraw.Draw(img)
    flame(d, cx, h * 0.88, 2.2 * s)  # sacred fire
    return bokeh(img, 60, [(255, 220, 180), (255, 180, 120)], 6, 22, seed=13, alpha=80)


def kubera(w, h):
    img = grad(w, h, [(0, (30, 40, 80)), (1, (20, 20, 40))])
    img = glow(img, (w / 2, h * 0.55), h * 0.5, (255, 200, 80), 1.0)
    d = ImageDraw.Draw(img)
    cx, s = w / 2, h / 1296
    d.rounded_rectangle([cx - 340 * s, h * 0.55, cx + 340 * s, h * 0.88], 20 * s, fill=(130, 60, 30), outline=GOLD, width=int(14 * s))
    d.pieslice([cx - 340 * s, h * 0.40, cx + 340 * s, h * 0.70], 180, 360, fill=(150, 70, 35), outline=GOLD, width=int(14 * s))
    rnd = random.Random(31)
    for _ in range(140):
        x, y, r = cx + rnd.gauss(0, 260) * s, h * 0.55 - abs(rnd.gauss(0, 120)) * s, rnd.uniform(16, 28) * s
        d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=(250, 210, 80), outline=(200, 150, 40), width=2)
    for _ in range(14):
        x, y = cx + rnd.uniform(-300, 300) * s, h * 0.5 - rnd.uniform(20, 140) * s
        d.polygon([(x, y - 20 * s), (x + 14 * s, y), (x, y + 20 * s), (x - 14 * s, y)], fill=(120, 220, 255))
    return bokeh(img, 40, [(255, 230, 150)], 6, 20, seed=4, alpha=90)


def rosette(d, x, y, r, petal, centre):
    for p in range(10):
        a = p * math.pi / 5
        d.ellipse([x + math.cos(a) * r * 0.7 - r * 0.45, y + math.sin(a) * r * 0.7 - r * 0.45,
                   x + math.cos(a) * r * 0.7 + r * 0.45, y + math.sin(a) * r * 0.7 + r * 0.45], fill=petal)
    d.ellipse([x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4], fill=centre)


def gold_flowers(w, h):
    img = grad(w, h, [(0, (40, 8, 30)), (1, (15, 5, 20))])
    img = glow(img, (w / 2, h / 2), h * 0.6, (255, 190, 80), 0.6)
    d = ImageDraw.Draw(img)
    s = h / 1296
    rnd = random.Random(41)
    for _ in range(26):
        rosette(d, rnd.uniform(0.15, 0.85) * w, rnd.uniform(0.25, 0.85) * h, rnd.uniform(40, 80) * s, (250, 200, 70), (255, 240, 170))
    cx = w / 2  # crown (the king)
    d.polygon([(cx - 160 * s, h * 0.2), (cx - 120 * s, h * 0.08), (cx - 60 * s, h * 0.16), (cx, h * 0.04),
               (cx + 60 * s, h * 0.16), (cx + 120 * s, h * 0.08), (cx + 160 * s, h * 0.2)], fill=(250, 200, 70))
    return bokeh(img, 60, [(255, 220, 120)], 6, 18, seed=42, alpha=100)


def gold_vs_clay(w, h):
    img = Image.new("RGB", (w, h))
    left = gold_flowers(w // 2, h)
    right = grad(w - w // 2, h, [(0, (150, 80, 50)), (1, (90, 45, 30))])
    dr = ImageDraw.Draw(right)
    rnd = random.Random(43)
    s = h / 1296
    for _ in range(18):
        rosette(dr, rnd.uniform(0.1, 0.9) * (w - w // 2), rnd.uniform(0.15, 0.9) * h, rnd.uniform(40, 80) * s, (190, 100, 60), (150, 70, 40))
    img.paste(left, (0, 0))
    img.paste(right, (w // 2, 0))
    d = ImageDraw.Draw(img)
    d.line([(w // 2, 0), (w // 2, h)], fill=GOLD, width=int(8 * s))
    return glow(img, (w / 2, h / 2), h * 0.25, (255, 220, 150), 0.6)


def dream(w, h):
    img = grad(w, h, [(0, (10, 10, 40)), (1, (40, 30, 80))])
    d = ImageDraw.Draw(img)
    rnd = random.Random(44)
    for _ in range(250):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h * 0.7), rnd.uniform(1, 2.5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 230, 255))
    s = h / 1296
    cx, cy = w / 2, h * 0.38
    img = glow(img, (cx, cy), h * 0.35, (255, 220, 150), 1.0)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - 75 * s, cy - 220 * s, cx - 45 * s, cy + 120 * s], 12 * s, fill=CREAM)  # namam in the sky
    d.rounded_rectangle([cx + 45 * s, cy - 220 * s, cx + 75 * s, cy + 120 * s], 12 * s, fill=CREAM)
    d.pieslice([cx - 75 * s, cy + 60 * s, cx + 75 * s, cy + 180 * s], 0, 180, fill=CREAM)
    d.rounded_rectangle([cx - 11 * s, cy - 220 * s, cx + 11 * s, cy + 130 * s], 10 * s, fill=(210, 20, 30))
    for k in range(5):  # sleeping palace roofs
        x = w * (0.1 + k * 0.2)
        d.polygon([(x - 160 * s, h), (x - 160 * s, h * 0.8), (x, h * 0.7), (x + 160 * s, h * 0.8), (x + 160 * s, h)], fill=(20, 15, 45))
    d.pieslice([w * 0.12 - 70 * s, h * 0.1, w * 0.12 + 70 * s, h * 0.1 + 140 * s], 90, 270, fill=(250, 240, 200))
    return img


def crow_offering(w, h):
    img = grad(w, h, [(0, (250, 200, 140)), (1, (220, 140, 90))])
    img = glow(img, (w * 0.75, h * 0.3), h * 0.3, (255, 240, 200), 0.8)
    d = ImageDraw.Draw(img)
    s = h / 1296
    cx, cy = w * 0.45, h * 0.78
    d.ellipse([cx - 380 * s, cy - 90 * s, cx + 380 * s, cy + 90 * s], fill=(40, 140, 60))  # leaf
    for k, dx in enumerate((-120, 0, 120)):  # rice balls
        d.ellipse([cx + dx * s - 55 * s, cy - 70 * s, cx + dx * s + 55 * s, cy + 10 * s], fill=CREAM)
    bx, by = cx + 360 * s, cy - 250 * s  # crow
    d.ellipse([bx - 110 * s, by - 60 * s, bx + 110 * s, by + 70 * s], fill=(25, 25, 30))
    d.ellipse([bx - 170 * s, by - 120 * s, bx - 70 * s, by - 30 * s], fill=(25, 25, 30))
    d.polygon([(bx - 170 * s, by - 80 * s), (bx - 230 * s, by - 65 * s), (bx - 165 * s, by - 55 * s)], fill=(40, 40, 40))
    d.polygon([(bx + 90 * s, by - 10 * s), (bx + 230 * s, by - 40 * s), (bx + 100 * s, by + 50 * s)], fill=(20, 20, 25))
    d.line([(bx - 20 * s, by + 60 * s), (bx - 30 * s, by + 150 * s)], fill=(20, 20, 20), width=int(8 * s))
    d.line([(bx + 30 * s, by + 60 * s), (bx + 30 * s, by + 150 * s)], fill=(20, 20, 20), width=int(8 * s))
    d.ellipse([bx - 140 * s, by - 95 * s, bx - 125 * s, by - 80 * s], fill=(250, 250, 250))
    for k in range(3):  # ancestor lamps
        x = w * (0.1 + k * 0.07)
        img = glow(img, (x, h * 0.6), 90 * s, (255, 160, 60), 0.8)
        d = ImageDraw.Draw(img)
        d.pieslice([x - 40 * s, h * 0.6, x + 40 * s, h * 0.64], 0, 180, fill=(190, 90, 40))
        flame(d, x + 15 * s, h * 0.61, s)
    return img


def golu(w, h):
    img = grad(w, h, [(0, (120, 30, 80)), (1, (60, 15, 50))])
    img = glow(img, (w / 2, h * 0.5), h * 0.5, (255, 180, 200), 0.5)
    d = ImageDraw.Draw(img)
    s = h / 1296
    rnd = random.Random(45)
    for k in range(7):  # 7 steps
        y = h * (0.25 + k * 0.1)
        x0, x1 = w * (0.38 - k * 0.04), w * (0.62 + k * 0.04)
        d.rectangle([x0, y + 50 * s, x1, y + 80 * s], fill=(240, 200, 100))
        n = 4 + k * 2
        for j in range(n):
            x = x0 + (j + 0.5) * (x1 - x0) / n
            col = rnd.choice([(250, 120, 40), (60, 160, 220), (230, 60, 110), (120, 200, 90), (250, 220, 80)])
            d.rounded_rectangle([x - 18 * s, y - 20 * s, x + 18 * s, y + 50 * s], 10 * s, fill=col)
            d.ellipse([x - 14 * s, y - 50 * s, x + 14 * s, y - 20 * s], fill=(240, 200, 160))
    return bokeh(img, 50, [(255, 220, 240)], 6, 18, seed=46, alpha=80)


def shani(w, h):
    img = grad(w, h, [(0, (5, 10, 35)), (1, (20, 20, 60))])
    d = ImageDraw.Draw(img)
    s = h / 1296
    rnd = random.Random(47)
    for _ in range(220):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(1, 2.4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 225, 255))
    px, py = w * 0.75, h * 0.3  # Saturn
    d.ellipse([px - 110 * s, py - 110 * s, px + 110 * s, py + 110 * s], fill=(200, 170, 110))
    d.ellipse([px - 240 * s, py - 40 * s, px + 240 * s, py + 40 * s], outline=(230, 210, 160), width=int(12 * s))
    d.ellipse([px - 110 * s, py - 110 * s, px + 110 * s, py - 10 * s], fill=(200, 170, 110))
    cx, cy = w * 0.35, h * 0.7  # sesame-oil lamp
    img = glow(img, (cx, cy - 60 * s), 260 * s, (255, 160, 60), 1.0)
    d = ImageDraw.Draw(img)
    d.pieslice([cx - 110 * s, cy - 50 * s, cx + 110 * s, cy + 70 * s], 0, 180, fill=(30, 30, 30))
    d.ellipse([cx - 110 * s, cy - 20 * s, cx + 110 * s, cy + 20 * s], fill=(15, 15, 15))
    flame(d, cx + 60 * s, cy - 10 * s, 2.2 * s)
    return img


def laddu(w, h):
    img = grad(w, h, [(0, (120, 40, 20)), (1, (60, 20, 10))])
    img = glow(img, (w / 2, h * 0.55), h * 0.5, (255, 200, 120), 0.8)
    d = ImageDraw.Draw(img)
    s = h / 1296
    cx, cy = w / 2, h * 0.62
    d.ellipse([cx - 520 * s, cy - 120 * s, cx + 520 * s, cy + 160 * s], fill=(210, 180, 90), outline=GOLD, width=int(12 * s))
    rnd = random.Random(48)
    for row, n in enumerate((5, 4, 3)):
        for k in range(n):
            x = cx + (k - (n - 1) / 2) * 170 * s
            y = cy - row * 120 * s
            d.ellipse([x - 85 * s, y - 85 * s, x + 85 * s, y + 85 * s], fill=(240, 150, 40))
            for _ in range(40):
                a, r = rnd.uniform(0, 6.28), rnd.uniform(0, 75) * s
                d.ellipse([x + math.cos(a) * r - 5 * s, y + math.sin(a) * r - 5 * s, x + math.cos(a) * r + 5 * s, y + math.sin(a) * r + 5 * s], fill=(250, 190, 70))
    return bokeh(img, 40, [(255, 220, 150)], 6, 18, seed=49, alpha=80)


def fruits(w, h):
    img = grad(w, h, [(0, (40, 90, 50)), (1, (20, 50, 30))])
    img = glow(img, (w / 2, h / 2), h * 0.5, (255, 230, 150), 0.5)
    d = ImageDraw.Draw(img)
    s = h / 1296
    cx, cy = w / 2, h * 0.6
    for k in range(6):  # banana bunch
        a = math.radians(200 + k * 14)
        d.arc([cx - 600 * s + k * 18 * s, cy - 330 * s, cx - 80 * s + k * 18 * s, cy + 190 * s], 200, 300, fill=(250, 220, 60), width=int(50 * s))
    d.ellipse([cx + 80 * s, cy - 200 * s, cx + 420 * s, cy + 160 * s], fill=(120, 70, 30))  # coconut
    d.ellipse([cx + 190 * s, cy - 90 * s, cx + 230 * s, cy - 50 * s], fill=(70, 40, 20))
    for k in range(3):  # betel leaves
        x = cx + (k - 1) * 150 * s
        d.ellipse([x - 70 * s, cy + 160 * s, x + 70 * s, cy + 330 * s], fill=(60, 160, 60))
    return img


def pongal(w, h):
    img = grad(w, h, [(0, (250, 190, 100)), (1, (200, 100, 50))])
    img = glow(img, (w / 2, h * 0.4), h * 0.4, (255, 250, 220), 0.7)
    d = ImageDraw.Draw(img)
    s = h / 1296
    cx, cy = w / 2, h * 0.62
    rnd = random.Random(50)
    for _ in range(60):  # overflowing pongal
        x, y, r = cx + rnd.uniform(-220, 220) * s, cy - 230 * s + rnd.uniform(-80, 30) * s, rnd.uniform(30, 60) * s
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(250, 230, 150))
    d.ellipse([cx - 300 * s, cy - 260 * s, cx + 300 * s, cy + 280 * s], fill=(180, 80, 40))
    d.ellipse([cx - 260 * s, cy - 280 * s, cx + 260 * s, cy - 200 * s], fill=(250, 230, 150))
    for k in range(3):
        d.ellipse([cx - (220 - k * 30) * s, cy - 30 * s + k * 60 * s, cx + (220 - k * 30) * s, cy + k * 60 * s], outline=CREAM, width=int(8 * s))
    for side in (-1, 1):  # sugarcane
        x = cx + side * 480 * s
        d.line([(x, h * 0.1), (x + side * 40 * s, h * 0.95)], fill=(120, 60, 110), width=int(40 * s))
        for k in range(6):
            yy = h * (0.15 + k * 0.14)
            d.line([(x - 25 * s, yy), (x + 25 * s, yy)], fill=(80, 40, 70), width=int(6 * s))
    return img


def japa(w, h):
    img = grad(w, h, [(0, (230, 110, 30)), (1, (150, 50, 20))])
    img = glow(img, (w / 2, h / 2), h * 0.5, (255, 220, 140), 0.7)
    d = ImageDraw.Draw(img)
    s = h / 1296
    cx, cy, R = w / 2, h * 0.47, 400 * s
    for k in range(108):
        a = k * 2 * math.pi / 108
        x, y = cx + math.cos(a) * R, cy + math.sin(a) * R * 0.8
        d.ellipse([x - 16 * s, y - 16 * s, x + 16 * s, y + 16 * s], fill=(110, 50, 30), outline=(170, 90, 50), width=2)
    d.ellipse([cx - 30 * s, cy + R * 0.8 - 10 * s, cx + 30 * s, cy + R * 0.8 + 50 * s], fill=GOLD)
    for k in range(9):  # tassel
        d.line([(cx, cy + R * 0.8 + 40 * s), (cx + (k - 4) * 12 * s, cy + R * 0.8 + 220 * s)], fill=(200, 20, 40), width=int(8 * s))
    return bokeh(img, 40, [(255, 240, 200)], 6, 18, seed=51, alpha=90)


def aarti(w, h):
    img = grad(w, h, [(0, (40, 15, 15)), (1, (90, 30, 20))])
    s = h / 1296
    cx, cy = w / 2, h * 0.62
    img = glow(img, (cx, cy - 120 * s), 420 * s, (255, 170, 60), 1.0)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 280 * s, cy - 30 * s, cx + 280 * s, cy + 70 * s], fill=(230, 180, 70), outline=(180, 120, 40), width=int(8 * s))
    flame(d, cx, cy, 3.4 * s)
    rnd = random.Random(52)
    for k in range(10):  # smoke curls
        y = cy - 260 * s - k * 60 * s
        x = cx + math.sin(k * 0.9) * 60 * s
        d.arc([x - 50 * s, y - 30 * s, x + 50 * s, y + 30 * s], 0, 180, fill=(200, 190, 190), width=int(4 * s))
    for side in (-1, 1):  # hands
        hx = cx + side * 420 * s
        d.ellipse([hx - 80 * s, cy + 20 * s, hx + 80 * s, cy + 180 * s], fill=(200, 140, 100))
    return bokeh(img, 50, [(255, 200, 120)], 6, 18, seed=53, alpha=70)


def sharing(w, h):
    img = grad(w, h, [(0, (250, 200, 120)), (1, (200, 110, 60))])
    d = ImageDraw.Draw(img)
    s = h / 1296
    rnd = random.Random(54)
    for k in range(7):  # people seated with leaf plates
        x = w * (0.1 + k * 0.13)
        y = h * 0.62
        d.ellipse([x - 45 * s, y - 230 * s, x + 45 * s, y - 140 * s], fill=(90, 50, 40))
        d.rounded_rectangle([x - 80 * s, y - 140 * s, x + 80 * s, y + 40 * s], 40 * s, fill=rnd.choice([(200, 60, 60), (60, 120, 180), (230, 160, 40), (120, 160, 80)]))
        d.ellipse([x - 110 * s, y + 60 * s, x + 110 * s, y + 130 * s], fill=(40, 140, 60))
        d.ellipse([x - 40 * s, y + 70 * s, x + 30 * s, y + 110 * s], fill=CREAM)
    d.rectangle([0, h * 0.82, w, h], fill=(150, 80, 40))
    return glow(img, (w / 2, h * 0.25), h * 0.3, (255, 240, 200), 0.6)


def fish(w, h):
    img = grad(w, h, [(0, (60, 150, 190)), (1, (20, 60, 100))])
    d = ImageDraw.Draw(img)
    s = h / 1296
    rnd = random.Random(55)
    for k in range(40):  # light rays
        x = rnd.uniform(0, w)
        d.line([(x, 0), (x + 120 * s, h * 0.6)], fill=(120, 200, 230), width=int(rnd.uniform(4, 14) * s))
    img = img.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(img)
    for _ in range(14):
        x, y, L = rnd.uniform(0.1, 0.9) * w, rnd.uniform(0.3, 0.85) * h, rnd.uniform(80, 150) * s
        col = rnd.choice([(250, 160, 60), (240, 220, 120), (220, 100, 70)])
        d.ellipse([x - L, y - L * 0.35, x + L, y + L * 0.35], fill=col)
        d.polygon([(x + L * 0.9, y), (x + L * 1.5, y - L * 0.4), (x + L * 1.5, y + L * 0.4)], fill=col)
        d.ellipse([x - L * 0.7, y - L * 0.12, x - L * 0.5, y + L * 0.06], fill=(20, 20, 20))
    for k in range(20):  # weeds
        x = w * k / 19
        d.line([(x, h), (x + math.sin(k) * 60 * s, h * 0.8)], fill=(40, 120, 60), width=int(14 * s))
    return bokeh(img, 50, [(220, 250, 255)], 4, 14, seed=56, alpha=110)


def month_wheel(w, h):
    img = grad(w, h, [(0, (40, 20, 60)), (1, (20, 10, 30))])
    d = ImageDraw.Draw(img)
    s = h / 1296
    cx, cy, R = w / 2, h / 2, 470 * s
    for k in range(12):
        a0, a1 = -90 + k * 30, -60 + k * 30
        col = (250, 140, 40) if k == 5 else ((90, 60, 120) if k % 2 else (70, 45, 100))
        d.pieslice([cx - R, cy - R, cx + R, cy + R], a0, a1, fill=col, outline=(30, 15, 40), width=int(6 * s))
    d.ellipse([cx - R * 0.45, cy - R * 0.45, cx + R * 0.45, cy + R * 0.45], fill=(30, 15, 40))
    img = glow(img, (cx + math.cos(math.radians(-90 + 165)) * R * 0.75, cy + math.sin(math.radians(-90 + 165)) * R * 0.75), 160 * s, (255, 200, 90), 1.0)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 90 * s, cy - 90 * s, cx + 90 * s, cy + 90 * s], fill=(255, 220, 140))  # the sun
    return img


SCENES = {"gold_flowers": gold_flowers, "gold_vs_clay": gold_vs_clay, "dream": dream, "crow_offering": crow_offering,
          "golu": golu, "shani_lamp": shani, "laddu": laddu, "fruits": fruits, "pongal": pongal, "japa_mala": japa,
          "aarti": aarti, "sharing": sharing, "fish_river": fish, "month_wheel": month_wheel,
          "garuda_wings": garuda, "kolam": kolam, "procession": procession, "wedding_mandapam": wedding, "kubera_treasure": kubera,"hills_sunrise": lambda w, h: hills(w, h), "hills_night": lambda w, h: hills(w, h, night=True),
          "maavilakku": lambda w, h: lamps(w, h, single=True), "diyas": lambda w, h: lamps(w, h),
          "namam": namam, "tulasi": tulasi, "lotus": lotus, "rain": clouds, "thaligai": meal, "potter": potter,
          "hundi": hundi, "garland": garland, "kanni_stars": kanni, "pooja_shelf": pooja}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in SCENES.items():
        fn(2304, 1296).save(f"{OUT}/{name}_h.png")
        fn(1296, 2304).save(f"{OUT}/{name}_v.png")
        print(name)


if __name__ == "__main__":
    main()
