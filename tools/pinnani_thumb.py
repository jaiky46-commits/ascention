r"""Pinnani thumbnails: Flow image + Tamil headline stack (yellow / white-on-red-slash / yellow),
optional red plate and falling-arrow icon. 1280x720 JPEG.

    .\.venv\Scripts\python tools\pinnani_thumb.py "D:\Claude Project\Pinnani\ep01-ambassador"
Reads <ep>\thumb.json: {"image": "flow/A01.jpg", "variants": {"A": {"lines": [...], "plate": "...", "arrow": true}}}
Each line: [text, "yellow"|"white"|"slash"]. Needs fribidi.dll on PATH (.venv\Scripts) for Tamil shaping.
"""
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1280, 720
YELLOW, WHITE, RED, INK = (255, 214, 30), (255, 255, 255), (214, 32, 24), (0, 0, 0)


def font(size, weight="ExtraBold"):
    f = ImageFont.truetype(os.path.join(ROOT, "fonts", "BalooThambi2-Variable.ttf"), size,
                           layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_name(weight)
    return f


def cover(im, bias_x=0.5):
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - W) * bias_x)
    y = round((im.height - H) / 2)
    return im.crop((x, y, x + W, y + H))


def fit(text, max_w, size):
    while size > 40:
        f = font(size)
        if f.getbbox(text)[2] <= max_w:
            return f
        size -= 4
    return font(size)


def brush(im, box, seed):
    """Rough black brush stroke behind a headline line (Mr.Tamilan-style reference)."""
    import random
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    m = Image.new("L", im.size, 0)
    pts = [(x0 + (x1 - x0) * i / 12, y0 + rng.uniform(-8, 6)) for i in range(13)]
    pts += [(x1 + rng.uniform(0, 26), y0 + (y1 - y0) * j / 6) for j in range(7)]
    pts += [(x0 + (x1 - x0) * i / 12, y1 + rng.uniform(-6, 8)) for i in range(12, -1, -1)]
    pts += [(x0 - rng.uniform(0, 26), y0 + (y1 - y0) * j / 6) for j in range(6, -1, -1)]
    ImageDraw.Draw(m).polygon(pts, fill=230)
    im.paste((8, 8, 8), (0, 0), m.filter(ImageFilter.GaussianBlur(2)))


def inset(im, ep, spec):
    """Paste a crop of a second image (e.g. a hand holding the product) with a feathered right edge."""
    src = Image.open(os.path.join(ep, spec["image"])).convert("RGB")
    fx0, fy0, fx1, fy1 = spec["crop"]
    src = src.crop((round(fx0 * src.width), round(fy0 * src.height), round(fx1 * src.width), round(fy1 * src.height)))
    x, y, w, h = spec["box"]
    src = src.resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(m)
    f = spec.get("feather", 140)
    for i in range(f):
        md.line([(w - 1 - i, 0), (w - 1 - i, h)], fill=int(255 * i / f))
    im.paste(src, (x, y), m)


def make(ep, cfg, key, var):
    im = cover(Image.open(os.path.join(ep, var.get("image", cfg["image"]))).convert("RGB"), var.get("bias_x", cfg.get("bias_x", 0.5)))
    if var.get("inset"):
        inset(im, ep, var["inset"])
    im = ImageEnhance.Color(im).enhance(1.35)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Brightness(im).enhance(1.08)
    # darken the text side so yellow/white pop
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for x in range(W):
        a = int(max(0, (x - W * 0.38) / (W * 0.62)) * 150)
        sd.line([(x, 0), (x, H)], fill=a)
    im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, shade.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im)
    x0, x1 = var.get("text_x", cfg.get("text_x", 560)), W - 40
    y = var.get("text_y", cfg.get("text_y", 40))
    for text, style in var["lines"]:
        f = fit(text, x1 - x0, var.get("size", 118))
        l, t, r, b = d.textbbox((0, 0), text, font=f, stroke_width=8)
        tx = x0 + (x1 - x0 - (r - l)) // 2 - l
        if style == "slash":
            pad = 26
            poly = [(tx + l - pad + 18, y + t - 10), (tx + r + pad + 18, y + t - 10),
                    (tx + r + pad - 18, y + b + 6), (tx + l - pad - 18, y + b + 6)]
            d.polygon(poly, fill=RED)
            d.text((tx, y), text, font=f, fill=WHITE, stroke_width=6, stroke_fill=INK)
        elif style.startswith("brush"):  # yellow/white on a black brush stroke, a trailing ?/?! in red
            brush(im, (tx + l - 20, y + t - 12, tx + r + 20, y + b + 10), key + text)
            d = ImageDraw.Draw(im)
            q = re.search(r"[?!]+$", text)
            body = text[:q.start()] if q else text
            d.text((tx, y), body, font=f, fill=WHITE if style == "brushwhite" else YELLOW, stroke_width=8, stroke_fill=INK)
            if q:
                d.text((tx + d.textlength(body, font=f), y), q.group(), font=f, fill=(255, 40, 30), stroke_width=8, stroke_fill=WHITE)
        else:
            d.text((tx, y), text, font=f, fill=YELLOW if style == "yellow" else WHITE, stroke_width=8, stroke_fill=INK)
        y += (b - t) + var.get("gap", 22)
    if var.get("arrow"):  # falling chart: three bars and a red arrow diving right
        ax, ay = cfg.get("arrow_x", 1130), cfg.get("arrow_y", y - 120)
        for i, h in enumerate((70, 48, 26)):
            d.rectangle([ax + i * 26, ay + 80 - h, ax + i * 26 + 16, ay + 80], fill=WHITE, outline=INK, width=3)
        d.line([(ax - 6, ay - 10), (ax + 40, ay + 30), (ax + 58, ay + 14), (ax + 96, ay + 66)], fill=RED, width=12)
        d.polygon([(ax + 112, ay + 86), (ax + 74, ay + 76), (ax + 104, ay + 46)], fill=RED)
    if var.get("plate"):
        f = font(46)
        l, t, r, b = d.textbbox((0, 0), var["plate"], font=f)
        px, py = var.get("plate_xy", cfg.get("plate_xy", (W - 70 - (r - l), 560)))  # right-aligned unless placed
        box = [px - 22, py - 10, px + (r - l) + 22, py + (b - t) + 26]
        d.rounded_rectangle([box[0] + 6, box[1] + 6, box[2] + 6, box[3] + 6], 12, fill=(0, 0, 0))
        d.rounded_rectangle(box, 12, fill=(196, 22, 18), outline=WHITE, width=5)
        d.text((px - l, py - t + 4), var["plate"], font=f, fill=WHITE)
    out = os.path.join(ep, f"thumbnail_{key}.jpg")
    im.save(out, quality=92)
    return out


def main():
    ep = sys.argv[1]
    cfg = json.load(open(os.path.join(ep, "thumb.json"), encoding="utf-8"))
    for key, var in cfg["variants"].items():
        print(make(ep, cfg, key, var))


if __name__ == "__main__":
    main()
