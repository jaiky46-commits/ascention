"""Skanda Sashti thumbnails: the long video uses the user's finished Flow thumbnail (ss_thumb_bg.jpg, Tamil text in it)
as is, plus the ASCENSION mark; the 3 Shorts get covers in the reference formula (pipeline/hook_thumbnail.py).

    .venv\\Scripts\\python tools\\ss_thumbs.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.hook_thumbnail import make_hook_thumbnail  # noqa: E402

F = "output/skanda-sashti/flow/"
SHORTS = [
    ("ss-peacock-short", ["ss_f15_murugan_peacock", "ss_f17_peacock_rooster"],
     dict(top="முருகனின் மயிலும் சேவலும்", hook="உண்மையில் யார்?", sub="கந்த சஷ்டி ரகசியம்", qmark=False)),
    ("ss-six-short", ["ss_f07_parvati_embrace"],
     dict(top="கந்த சஷ்டி விரதம்", number="6", hook="ஏன் சரியாக 6 நாள்?", sub="ஆறுமுகன் ரகசியம்", qmark=False)),
    ("ss-sikkal-short", ["ss_f09_sikkal_vel"],
     dict(top="கந்த சஷ்டி அதிசயம்", hook="முருகனுக்கு வியர்க்குமா?", sub="சிக்கல் சிங்காரவேலர்", qmark=True)),
]


def brand_only(src, out, size=(1280, 720)):
    from PIL import Image, ImageDraw, ImageFont
    from pipeline.visuals import _cover_crop
    im = _cover_crop(Image.open(src).convert("RGB"), size[0], size[1], bias_y=0.5)
    d = ImageDraw.Draw(im)
    bf = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", "palab.ttf"), size[0] // 48)
    bw = d.textbbox((0, 0), "ASCENSION", font=bf)[2]
    bx, by = size[0] - bw - 38, 18
    d.text((bx, by), "ASCENSION", font=bf, fill=(255, 205, 40), stroke_width=2, stroke_fill=(0, 0, 0))
    d.rectangle([bx, by + bf.size + 6, bx + bw, by + bf.size + 9], fill=(255, 205, 40))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, quality=95)


def main():
    cfg = json.load(open("config_doc.json", encoding="utf-8"))
    brand_only(F + "ss_thumb_bg.jpg", "output/skanda-sashti/skanda-sashti.thumb.jpg")
    print("output/skanda-sashti/skanda-sashti.thumb.jpg (your Flow thumbnail)")
    for slug, photos, text in SHORTS:
        out = f"output/{slug}/{slug}.thumb.jpg"
        make_hook_thumbnail([F + p + ".jpg" for p in photos], out, cfg, size=(1080, 1920), **text)
        print(out)


if __name__ == "__main__":
    main()
