"""Thumbnail in the reference channel's formula (user 2026-10-06, Ragasiya Ulagam, "ஸ்ரீரங்கத்தின் 10 மர்மங்கள்"):
one or two hero photos blended (left/right, or top/bottom on a vertical Shorts cover), saturation and contrast
pushed, red smoke behind the text, a huge cracked-gold number, the Tamil hook in 3D gold on a red brush stroke,
a white sub-line, a big red "?" and the ASCENSION mark. Text must only promise what the video delivers.

Brief: "thumbnail": {"hook": {"images": [...], "number": "5", "hook": "...", "sub": "...", "top": "...", "qmark": true}}
"""
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from .visuals import _cover_crop, _font, _wrap


def _gold_text(canvas, xy, text, font, depth=8, stroke=10, crack=False, seed=7):
    """3D gold lettering: soft drop shadow, dark-amber extrusion, heavy black outline, vertical gold gradient,
    optional hairline cracks. xy is where the text's own origin goes (as ImageDraw.text would place it)."""
    probe = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = probe.textbbox((0, 0), text, font=font, stroke_width=stroke)
    pad = stroke + depth + 30
    W, H = r - l + 2 * pad, b - t + 2 * pad
    org = (pad - l, pad - t)
    fill_m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(fill_m).text(org, text, font=font, fill=255)
    out_m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(out_m).text(org, text, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
    x, y = int(xy[0] + l - pad), int(xy[1] + t - pad)
    shadow = out_m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.75))
    canvas.paste((0, 0, 0), (x + depth + 6, y + depth + 10), shadow)
    for i in range(depth, 0, -1):
        canvas.paste((95, 45, 5), (x + i, y + i), out_m)
    canvas.paste((0, 0, 0), (x, y), out_m)
    grad = Image.new("RGB", (1, H))
    top, mid, bot = (255, 246, 170), (255, 200, 40), (190, 105, 10)
    for yy in range(H):
        f = yy / max(1, H - 1)
        c0, c1, ff = (top, mid, f / 0.5) if f < 0.5 else (mid, bot, (f - 0.5) / 0.5)
        grad.putpixel((0, yy), tuple(int(c0[k] + (c1[k] - c0[k]) * ff) for k in range(3)))
    canvas.paste(grad.resize((W, H)), (x, y), fill_m)
    if crack:
        rnd = random.Random(seed)
        cr = Image.new("L", (W, H), 0)
        cd = ImageDraw.Draw(cr)
        for _ in range(int(W * H / 16000)):
            px, py = rnd.uniform(0, W), rnd.uniform(0, H)
            pts = [(px, py)]
            for _ in range(rnd.randint(3, 7)):
                px += rnd.uniform(-W * 0.025, W * 0.025)
                py += rnd.uniform(-H * 0.03, H * 0.03)
                pts.append((px, py))
            cd.line(pts, fill=255, width=rnd.choice((1, 2, 2)))
        cr = ImageChops.multiply(cr, fill_m)
        canvas.paste((150, 85, 10), (x, y), cr.point(lambda v: int(v * 0.6)))


def _brush(canvas, box, color=(205, 18, 18), seed=3):
    """A red brush-stroke banner with ragged edges behind a line of text."""
    x0, y0, x1, y1 = box
    rnd = random.Random(seed)
    m = Image.new("L", canvas.size, 0)
    pts, n = [], 28
    for i in range(n + 1):
        pts.append((x0 + (x1 - x0) * i / n, y0 + rnd.uniform(-10, 10)))
    pts.append((x1 + rnd.uniform(10, 40), (y0 + y1) / 2))
    for i in range(n, -1, -1):
        pts.append((x0 + (x1 - x0) * i / n, y1 + rnd.uniform(-10, 10)))
    pts.append((x0 - rnd.uniform(10, 40), (y0 + y1) / 2))
    ImageDraw.Draw(m).polygon(pts, fill=230)
    m = m.filter(ImageFilter.GaussianBlur(3))
    layer = Image.new("RGB", canvas.size, color)
    grad = Image.linear_gradient("L").resize(canvas.size)
    layer = Image.composite(Image.new("RGB", canvas.size, (110, 0, 0)), layer, grad.point(lambda v: int(v * 0.6)))
    canvas.paste(layer, (0, 0), m)


def _blend(paths, w, h):
    """One picture full frame, or two cross-faded smoothly: left to right (16:9) or top to bottom (vertical)."""
    ims = [Image.open(p).convert("RGB") for p in paths]
    if len(ims) == 1:
        return _cover_crop(ims[0], w, h, bias_y=0.45)
    vertical = h > w
    if vertical:
        a, b = _cover_crop(ims[0], w, h, bias_y=0.2), _cover_crop(ims[1], w, h, bias_y=0.8)
        ramp = [255 if y < h * 0.36 else 0 if y > h * 0.62 else int(255 * (h * 0.62 - y) / (h * 0.26)) for y in range(h)]
        mask = Image.new("L", (1, h))
        mask.putdata(ramp)
    else:
        a, b = _cover_crop(ims[0], w, h, bias_x=0.3), _cover_crop(ims[1], w, h, bias_x=0.7)
        ramp = [255 if x < w * 0.36 else 0 if x > w * 0.64 else int(255 * (w * 0.64 - x) / (w * 0.28)) for x in range(w)]
        mask = Image.new("L", (w, 1))
        mask.putdata(ramp)
    return Image.composite(a, b, mask.resize((w, h)))


def make_hook_thumbnail(images, out_path, config, size=(1280, 720), number=None, hook=None, sub=None, top=None,
                        qmark=True, brand="ASCENSION"):
    w, h = size
    vertical = h > w
    canvas = _blend(images, w, h)
    canvas = ImageEnhance.Contrast(ImageEnhance.Color(canvas).enhance(1.35)).enhance(1.18)
    vig = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vig).ellipse([-w * 0.15, -h * 0.2, w * 1.15, h * 1.2], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(min(w, h) // 6))
    canvas = Image.composite(canvas, Image.new("RGB", (w, h), (0, 0, 0)), vig.point(lambda v: 70 + int(v * 0.73)))
    smoke = Image.new("L", (w, h), 0)
    sb = [w * 0.12, h * 0.28, w * 0.92, h * 0.86] if not vertical else [-w * 0.1, h * 0.3, w * 1.1, h * 0.8]
    ImageDraw.Draw(smoke).ellipse(sb, fill=150)
    canvas.paste((120, 8, 0), (0, 0), smoke.filter(ImageFilter.GaussianBlur(min(w, h) // 9)))
    d = ImageDraw.Draw(canvas)

    def bold(s):
        return _font(config, "bold", s)

    def fit(text, size0, max_w, stroke):
        s = size0
        while s > 24 and d.textbbox((0, 0), text, font=bold(s), stroke_width=stroke)[2] > max_w:
            s -= 4
        return bold(s)

    def white(text, x, y, f, stroke=6):
        ImageDraw.Draw(canvas).text((x, y), text, font=f, fill=(255, 255, 255), stroke_width=stroke, stroke_fill=(0, 0, 0))

    if vertical:
        y = int(h * 0.08)
        if top:
            f = fit(top, int(w * 0.11), int(w * 0.88), 6)
            for ln in _wrap(d, top, f, int(w * 0.88)):
                bb = d.textbbox((0, 0), ln, font=f)
                white(ln, (w - bb[2]) / 2, y - bb[1], f)
                y += int((bb[3] - bb[1]) * 1.45)
        y += int(h * 0.03)
        if number:
            f = fit(number, int(w * 0.36), int(w * 0.9), 12)
            bb = d.textbbox((0, 0), number, font=f, stroke_width=12)
            _gold_text(canvas, ((w - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), number, f, depth=10, stroke=12, crack=True)
            y += (bb[3] - bb[1]) + int(h * 0.04)
        if hook:
            f = fit(hook, int(w * 0.14), int(w * 0.84), 8)
            for ln in _wrap(d, hook, f, int(w * 0.84)):
                bb = d.textbbox((0, 0), ln, font=f, stroke_width=8)
                lw, lh = bb[2] - bb[0], bb[3] - bb[1]
                _brush(canvas, ((w - lw) / 2 - 30, y - 16, (w + lw) / 2 + 30, y + lh + 22))
                _gold_text(canvas, ((w - lw) / 2 - bb[0], y - bb[1]), ln, f, depth=6, stroke=8)
                y += int(lh * 1.5)
        if sub:
            y = max(y + int(h * 0.02), int(h * 0.66))
            f = fit(sub, int(w * 0.085), int(w * 0.88), 6)
            for ln in _wrap(d, sub, f, int(w * 0.88)):
                bb = d.textbbox((0, 0), ln, font=f)
                white(ln, (w - bb[2]) / 2, y - bb[1], f)
                y += int((bb[3] - bb[1]) * 1.45)
    else:
        x_text = int(w * 0.07)
        if number:
            fn = bold(int(h * 0.62))
            bb = d.textbbox((0, 0), number, font=fn, stroke_width=14)
            _gold_text(canvas, (int(w * 0.06) - bb[0], int(h * 0.2) - bb[1]), number, fn, depth=12, stroke=14, crack=True)
            x_text = int(w * 0.06) + (bb[2] - bb[0]) + int(w * 0.035)
        avail = int(w * 0.94) - x_text - (int(w * 0.11) if qmark else 0)
        sy = int(h * 0.42)
        if hook:
            f = fit(hook, int(h * 0.17), avail, 8)
            bb = d.textbbox((0, 0), hook, font=f, stroke_width=8)
            lw, lh = bb[2] - bb[0], bb[3] - bb[1]
            hy = int(h * 0.3)
            _brush(canvas, (x_text - 24, hy - 14, x_text + lw + 24, hy + lh + 24))
            _gold_text(canvas, (x_text - bb[0], hy - bb[1]), hook, f, depth=7, stroke=8)
            sy = hy + lh + int(h * 0.08)
        if sub:
            f = fit(sub, int(h * 0.12), avail, 6)
            bb = d.textbbox((0, 0), sub, font=f)
            white(sub, x_text - bb[0], sy - bb[1], f)
        if top:
            f = fit(top, int(h * 0.075), int(w * 0.7), 5)
            white(top, int(w * 0.05), int(h * 0.05), f, 5)
    if qmark:
        fq = bold(int(w * 0.34) if vertical else int(h * 0.5))
        qx, qy = (int(w * 0.72), int(h * 0.02)) if vertical else (int(w * 0.85), int(h * 0.2))
        glow = Image.new("L", (w, h), 0)
        ImageDraw.Draw(glow).text((qx, qy), "?", font=fq, fill=255, stroke_width=16, stroke_fill=255)
        canvas.paste((255, 120, 0), (0, 0), glow.filter(ImageFilter.GaussianBlur(14)))
        ImageDraw.Draw(canvas).text((qx, qy), "?", font=fq, fill=(230, 20, 20), stroke_width=8, stroke_fill=(0, 0, 0))
    if brand:
        d = ImageDraw.Draw(canvas)
        try:
            bf = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "palab.ttf"), max(18, w // 48))
        except OSError:
            bf = _font(config, "bold", max(18, w // 48))
        bw = d.textbbox((0, 0), brand, font=bf)[2]
        bx, by = w - bw - int(w * 0.03), int(h * (0.015 if vertical else 0.025))
        d.text((bx, by), brand, font=bf, fill=(255, 205, 40), stroke_width=2, stroke_fill=(0, 0, 0))
        d.rectangle([bx, by + bf.size + 6, bx + bw, by + bf.size + 9], fill=(255, 205, 40))
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    canvas.save(out_path, quality=93)
