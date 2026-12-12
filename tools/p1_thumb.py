"""Srirangam (Perumal 1) thumbnail: the user's finished Flow thumbnail (p01_thumb_bg.jpg) as is, plus the ASCENSION mark."""
import os
from PIL import Image, ImageDraw, ImageFont
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.visuals import _cover_crop  # noqa: E402

src = "output/perumal-01/flow/p01_thumb_bg.jpg"
im = _cover_crop(Image.open(src).convert("RGB"), 1280, 720, bias_y=0.5)
d = ImageDraw.Draw(im)
bf = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "palab.ttf"), 1280 // 48)
bw = d.textbbox((0, 0), "ASCENSION", font=bf)[2]
bx, by = 38, 18
d.text((bx, by), "ASCENSION", font=bf, fill=(255, 205, 40), stroke_width=2, stroke_fill=(0, 0, 0))
d.rectangle([bx, by + bf.size + 6, bx + bw, by + bf.size + 9], fill=(255, 205, 40))
im.save("output/perumal-01/perumal-01.thumb.jpg", quality=95)
print("output/perumal-01/perumal-01.thumb.jpg from p01_thumb_bg.jpg (as is)")
