"""Kakabhushundi thumbnails: long 1280x720 + 3 Shorts covers 1080x1920 from flow/covers/clean_*.jpg (watermark already removed)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
os.environ["PATH"] = os.path.join(ROOT, ".venv", "Scripts") + os.pathsep + os.environ["PATH"]
from PIL import Image, ImageDraw, ImageFont
import numpy as np
P = "output/Ascention/kakabhushundi-crow-sage"
ORANGE, GOLD = (255, 90, 54), (212, 175, 55)
def tf(size, var="ExtraBold"):
    f = ImageFont.truetype("fonts/BalooThambi2-Variable.ttf", size, layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_name(var); return f
def fit(img, w, h, bx=0.5):
    s = max(w / img.width, h / img.height); im = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = round((im.width - w) * bx); y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))
def grad_top(im, frac, strength):
    a = np.asarray(im).astype(np.float32); h = a.shape[0]; n = int(h * frac)
    k = 1 - strength * (1 - np.arange(h) / n).clip(0, 1) ** 1.3
    return Image.fromarray((a * k[:, None, None]).astype(np.uint8))
def text(d, xy, s, f, anchor="la", stroke=8):
    d.text(xy, s, font=f, fill="white", stroke_width=stroke, stroke_fill=ORANGE, anchor=anchor)
def badge(d, xy, s, f, anchor_center=False):
    l, t, r, b = d.textbbox((0, 0), s, font=f); w, h = r - l, b - t; pad = 22
    x, y = xy
    if anchor_center: x -= (w + 2 * pad) // 2
    d.rounded_rectangle((x, y, x + w + 2 * pad, y + h + 2 * pad), 18, fill=ORANGE)
    d.text((x + pad - l, y + pad - t), s, font=f, fill=(25, 12, 8))
    return y + h + 2 * pad
def long_(out, lines, badge_s, sub):
    im = fit(Image.open(f"{P}/flow/covers/clean_long.jpg").convert("RGB"), 1280, 720, 0.5)
    d = ImageDraw.Draw(im); y = badge(d, (50, 60), badge_s, tf(44, "Bold"))
    f = tf(118); y += 30
    for ln in lines:
        text(d, (50, y), ln, f, stroke=9); y += 160
    d.line((50, y + 8, 520, y + 8), fill=GOLD, width=5)
    d.text((50, y + 28), sub, font=ImageFont.truetype("C:/Windows/Fonts/palab.ttf", 40), fill=GOLD, stroke_width=3, stroke_fill="black")
    im.save(out, quality=94)
def short(out, src, lines, badge_s, size=128, bx=0.5):
    im = fit(Image.open(f"{P}/flow/covers/{src}").convert("RGB"), 1080, 1920, bx)
    im = grad_top(im, 0.4, 0.75); d = ImageDraw.Draw(im)
    y = badge(d, (540, 130), badge_s, tf(46, "Bold"), True); y += 24
    d.line((300, y, 780, y), fill=GOLD, width=5); y += 24
    f = tf(size)
    for ln in lines:
        text(d, (540, y), ln, f, "ma", 8); y += int(size * 1.35)
    im.save(out, quality=94)
long_(f"{P}/thumbnail_long_1280x720.jpg", ["காகத்தில்", "ஒரு முனிவர்?!"], "காகபுசுண்டி", "The Crow Sage")
short(f"{P}/cover_short1_1080x1920.jpg", "clean_short1.jpg", ["காகத்தின் உடலில்", "முனிவர்?!"], "காகபுசுண்டி", 100)
short(f"{P}/cover_short2_1080x1920.jpg", "clean_short2.jpg", ["வாய்க்குள்", "என்ன?!"], "குழந்தை ராமன்", 150)
short(f"{P}/cover_short3_1080x1920.jpg", "clean_short3.jpg", ["17 சமாதிகளா?!"], "காகபுஜண்டர் சித்தர்", 112)
print("ok")
