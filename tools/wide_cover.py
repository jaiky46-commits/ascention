"""16:9 long-video thumbnail in the channel's Shorts-cover style (the user's reference: thiruparankundram-short cover):
full-bleed Flow photo, warm wash, orange rounded badge, gold rule, huge 2-line Tamil hook ending "?!", thick orange stroke.

    python tools/wide_cover.py <photo> "<hook line 1>|<hook line 2>" "<badge>" <out.jpg> [bias_x]

Run with the render PATH (ffmpeg bin on PATH) so Pillow loads libraqm; without it Tamil vowel signs break.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, features

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.thumbnail import _display_font, _hex  # noqa: E402
from pipeline.visuals import _cover_crop  # noqa: E402

W, H = 1280, 720


def make(photo, hook_lines, badge, out, bias_x=0.5, bias_y=0.35, brand="ASCENSION"):
    assert features.check("raqm"), "libraqm not loaded: run with the ffmpeg bin folder on PATH"
    cfg = json.load(open("config_shorts.json", encoding="utf-8"))
    theme = cfg["theme"]
    pop, accent, dark = _hex(theme.get("accent_bold", theme["accent"])), _hex(theme["accent"]), _hex(theme["bg_dark"])
    img = _cover_crop(Image.open(photo).convert("RGB"), W, H, bias_y=bias_y, bias_x=bias_x)
    img = Image.blend(img, Image.new("RGB", (W, H), pop), 0.08)
    grad = Image.new("L", (1, H), 0)
    for y in range(H):
        grad.putpixel((0, y), int(255 * min(1.0, max(0.0, (y - H * 0.18) / (H * 0.82))) * 0.80))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, grad.resize((W, H)))
    d = ImageDraw.Draw(img, "RGBA")

    size = int(H * 0.21)
    while True:
        f = _display_font(cfg, size)
        widest = max(d.textbbox((0, 0), ln, font=f)[2] for ln in hook_lines)
        if widest <= W * 0.90 or size < 40:
            break
        size = int(size * 0.94)
    line_h = int(size * 1.12)
    y = H - int(H * 0.06) - line_h * len(hook_lines)
    stroke = max(4, int(size * 0.07))
    y_text = y
    for ln in hook_lines:
        bb = d.textbbox((0, 0), ln, font=f)
        d.text(((W - (bb[2] - bb[0])) / 2, y_text), ln, font=f, fill=(255, 255, 255), stroke_width=stroke, stroke_fill=pop)
        y_text += line_h
    rule_y = y - int(size * 0.18)
    d.rectangle([(W - 170) / 2, rule_y, (W + 170) / 2, rule_y + 8], fill=accent)
    kf = _display_font(cfg, int(H * 0.06))
    bb = d.textbbox((0, 0), badge, font=kf)
    kw, kh = bb[2] - bb[0], bb[3] - bb[1]
    px, py = int(kh * 0.9), int(kh * 0.5)
    bw, bh = kw + 2 * px, kh + 2 * py
    bx, by = (W - bw) / 2, rule_y - int(H * 0.03) - bh
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=int(bh * 0.3), fill=pop)
    d.text((bx + px, by + py - bb[1]), badge, font=kf, fill=dark)
    from PIL import ImageFont
    bf = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "palab.ttf"), 26)
    bw2 = d.textbbox((0, 0), brand, font=bf)[2]
    d.text((W - bw2 - 30, 18), brand, font=bf, fill=(255, 205, 40), stroke_width=2, stroke_fill=(0, 0, 0))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out, quality=94)
    print(out)


if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2].split("|"), sys.argv[3], sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 0.5)
