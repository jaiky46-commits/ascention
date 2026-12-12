"""Unsolved Universe Ep1 Short #2 (Venus 2020 / boy-who-cried-wolf angle). Reuses cosmic_ep01_short.
    .venv\Scripts\python tools\cosmic_ep01_short2.py   ->  short2/
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cosmic_ep01_short as c
from PIL import Image, ImageDraw, ImageFont

c.OUT = os.path.join(c.EP, "short2"); os.makedirs(c.OUT, exist_ok=True)
fi, AS = c.fi, c.AS
c.LINES = [
    ("In twenty twenty, scientists announced a gas in the clouds of Venus that only life should make.", fi("Sulfuric_cloud_planet_Venus"), "cover"),
    ("Headlines everywhere. Alien life, right next door.", os.path.join(AS, "n_venusreal.jpg"), "real"),
    ("Then other scientists looked at the same data. And something strange happened.", fi("Research_papers_with_magnifier"), "cover"),
    ("There is an old story about a boy who cried wolf. Science has its own version.", fi("Shepherd_boy_shouting"), "cover"),
    ("Five years later, a similar claim came back, about a planet far outside our solar system.", fi("Space_telescope_in_sunlight"), "cover"),
    ("And this time the number sounded even stronger. Ninety-nine point seven percent.", fi("Glowing_wave_line"), "cover"),
    ("So why won't scientists trust it? The full case is in the linked video.", fi("Glowing_nebula_question"), "cover"),
]

def cover():
    W, H = c.W, c.H
    img = Image.open(fi("Cartoon_grey_wolf")).convert("RGB")
    s = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    x = (img.width - W) // 2; img = img.crop((x, 0, x + W, H))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(5, 12, 24, int(max(0, (y - H * 0.35) / (H * 0.65)) * 200)))
    img = Image.alpha_composite(img.convert("RGBA"), ov); d = ImageDraw.Draw(img)
    big = ImageFont.truetype(c.FONT, 190); mid = ImageFont.truetype(c.FONT, 64)
    def txt(t, y, f, fill, st):
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill, stroke_width=st, stroke_fill=(0, 0, 0))
    d.rounded_rectangle((300, 1050, 780, 1140), 40, fill=(255, 183, 77))
    txt("2020 + 2025", 1048, mid, (20, 20, 20), 0)
    txt("CRIED", 1160, big, (255, 255, 255), 12)
    txt("ALIEN?!", 1350, big, (255, 183, 77), 12)
    img.convert("RGB").save(os.path.join(c.OUT, "ep01_short2_cover.jpg"), quality=92)

c.cover = cover
c.main()
