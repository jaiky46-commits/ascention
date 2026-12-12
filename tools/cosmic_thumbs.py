"""Compose the YouTube thumbnails (1280x720) for Unsolved Universe: cut-out cartoon subject + bold question text.
    .venv\\Scripts\\python tools\\cosmic_thumbs.py
"""
import glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = f"{ROOT}/output/new-explainer-channel/cosmic-history"
OUT = f"{ROOT}/output/new-explainer-channel/thumbnails"; os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FONT = "C:/Windows/Fonts/seguibl.ttf"


def find(pat): return sorted(glob.glob(pat))[0]


def cutout(path, tol=34, feather=2.0):
    im = Image.open(path).convert("RGB"); a = np.asarray(im).astype(np.float32)
    bg = np.median(np.concatenate([a[:12, :12].reshape(-1, 3), a[-12:, :12].reshape(-1, 3), a[:12, -12:].reshape(-1, 3)]), axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(-1))
    m = np.clip((dist - tol) / 28.0, 0, 1)
    mask = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(feather))
    out = im.convert("RGBA"); out.putalpha(mask)
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


def backdrop(c1=(8, 22, 40), c2=(19, 49, 76), glow=(29, 233, 182), gx=0.72, gy=0.5):
    y = np.linspace(0, 1, H)[:, None, None]; x = np.linspace(0, 1, W)[None, :, None]
    base = np.array(c1) * (1 - y) + np.array(c2) * y
    r = np.sqrt((x - gx) ** 2 + ((y - gy) * 0.8) ** 2)
    g = np.clip(1 - r / 0.55, 0, 1) ** 2.2
    base = base + g * (np.array(glow) * 0.55)
    img = Image.fromarray(np.clip(base, 0, 255).astype("uint8")).convert("RGBA")
    d = ImageDraw.Draw(img); rng = np.random.default_rng(3)
    for _ in range(170):
        sx, sy, sr = int(rng.integers(0, W)), int(rng.integers(0, H)), float(rng.choice([1, 1, 1.5, 2]))
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(220, 235, 255, int(rng.integers(90, 230))))
    return img


def paste_fit(base, sub, cx, cy, height, rot=0):
    s = height / sub.height; sub = sub.resize((max(1, int(sub.width * s)), height), Image.LANCZOS)
    if rot: sub = sub.rotate(rot, expand=True, resample=Image.BICUBIC)
    glow = sub.copy().filter(ImageFilter.GaussianBlur(26))
    base.alpha_composite(glow, (int(cx - sub.width / 2), int(cy - sub.height / 2)))
    base.alpha_composite(sub, (int(cx - sub.width / 2), int(cy - sub.height / 2)))


def text(base, lines, x, y, size, colors, stroke=10, gap=1.02):
    f = ImageFont.truetype(FONT, size); d = ImageDraw.Draw(base)
    for i, (ln, col) in enumerate(zip(lines, colors)):
        yy = y + int(i * size * gap)
        d.text((x, yy + 8), ln, font=f, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
        d.text((x, yy), ln, font=f, fill=col, stroke_width=stroke, stroke_fill=(5, 12, 24, 255))


def badge(base, label, x, y, size=34, fill=(255, 183, 77, 255)):
    f = ImageFont.truetype(FONT, size); d = ImageDraw.Draw(base)
    tw = d.textlength(label, font=f)
    d.rounded_rectangle((x, y, x + tw + 36, y + size + 22), radius=14, fill=fill)
    d.text((x + 18, y + 8), label, font=f, fill=(8, 22, 38, 255))


# ---- Ep.1: ALIEN LIFE... OR A MISTAKE?
t = backdrop(glow=(29, 233, 182), gx=0.74)
planet = cutout(find(f"{CH}/ep01-the-997-problem/flow_images/Teal_ocean_world*.jpg"))
stamp = cutout(find(f"{CH}/ep01-the-997-problem/flow_images/Giant_red_stamp*.jpg"))
paste_fit(t, planet, 930, 430, 520)
paste_fit(t, stamp, 1010, 150, 300, rot=-8)
text(t, ["ALIEN LIFE...", "OR A", "MISTAKE?"], 40, 70, 128, [(255, 255, 255, 255), (255, 183, 77, 255), (239, 83, 80, 255)])
badge(t, "99.7% SURE", 44, 600)
t.convert("RGB").save(f"{OUT}/ep01_thumbnail.jpg", quality=93)

# ---- Ep.2: TOO OLD?
t = backdrop(c2=(30, 20, 70), glow=(160, 110, 255), gx=0.7)
crib = cutout(find(f"{CH}/ep02-the-impossible-galaxies/flow_images/Galaxy_sitting_in_baby_crib*.jpg"), tol=26)
paste_fit(t, crib, 960, 370, 660)
text(t, ["TOO", "OLD?"], 50, 80, 200, [(255, 255, 255, 255), (255, 183, 77, 255)], stroke=12, gap=0.95)
badge(t, "290 MILLION YEARS OLD", 54, 600, 32)
t.convert("RGB").save(f"{OUT}/ep02_thumbnail.jpg", quality=93)
print("thumbnails ->", OUT)
