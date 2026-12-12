"""Cover for chola5-thanjavur-builder-short in the Parthasarathy Short-3 style: black top fade, salmon badge, tan rule,
2-line white headline with brown outline, Flow art below."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
os.environ["PATH"] = os.path.join(ROOT, ".venv", "Scripts") + os.pathsep + os.environ["PATH"]
from PIL import Image, ImageDraw, ImageFont
import numpy as np
SALMON, BROWN, TAN = (245, 140, 115), (92, 38, 18), (205, 170, 95)
OUT = "output/Ascention/chola5-thanjavur-builder-short/chola5-thanjavur-builder-short.thumb.jpg"
SRC = "output/Ascention/Completed/chola-5-temples/flow/c5_f01_thanjavur.jpg"
def tf(size, var="ExtraBold"):
    f = ImageFont.truetype("fonts/BalooThambi2-Variable.ttf", size, layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_name(var); return f
W, H = 1080, 1920
src = Image.open(SRC).convert("RGB")
s = H / src.height; im = src.resize((round(src.width * s), H), Image.LANCZOS)
x = round((im.width - W) * 0.57); im = im.crop((x, 0, x + W, H))
a = np.asarray(im).astype(np.float32); n = int(H * 0.36)
k = 1 - 0.97 * (1 - np.arange(H) / n).clip(0, 1) ** 1.1
im = Image.fromarray((a * k[:, None, None]).astype(np.uint8)); d = ImageDraw.Draw(im)
bf = tf(64, "Bold"); t = "தஞ்சை பெரிய கோயில்"
l, tp, r, b = d.textbbox((0, 0), t, font=bf); bw, bh = r - l, b - tp; padx, pady = 56, 26
bx, by = (W - bw - 2 * padx) // 2, 215
d.rounded_rectangle((bx, by, bx + bw + 2 * padx, by + bh + 2 * pady), 60, fill=SALMON)
d.text((bx + padx - l, by + pady - tp), t, font=bf, fill=(25, 12, 8))
y = by + bh + 2 * pady + 38
d.line((90, y, W - 90, y), fill=TAN, width=3); y += 30
for ln in ["கட்டியவர் பெயர்…", "கல்லில் எங்கே?!"]:
    size = 128
    while d.textbbox((0, 0), ln, font=tf(size), stroke_width=8)[2] > W - 100: size -= 4
    d.text((W // 2, y), ln, font=tf(size), fill="white", stroke_width=9, stroke_fill=BROWN, anchor="ma"); y += int(size * 1.3)
im.save(OUT, quality=94); print(OUT)
