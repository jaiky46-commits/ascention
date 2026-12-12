"""Thumbnails for the five forgotten Chola temples long video and its 3 Shorts, in the reference channel's formula
(pipeline/hook_thumbnail.py): your Flow photos, a cracked-gold number, the Tamil hook in 3D gold on a red brush stroke,
a white sub-line and a red "?". The long video uses the user's own finished Flow thumbnail (c5_thumb_bg.jpg, Tamil
text already in it and spelled right) as it is, with only the ASCENSION mark added.

    .venv\\Scripts\\python tools\\c5_thumbs.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.hook_thumbnail import make_hook_thumbnail  # noqa: E402

F = "output/chola-5-temples/flow/"
THUMBS = [
    ("chola-5-temples", (1280, 720), "c5_thumb_bg", ["c5_f01_thanjavur", "c5_f02_field_lingam"],
     dict(number="5", hook="கைவிடப்பட்ட", sub="சிவன் கோயில்கள்", qmark=True)),
    ("chola5-rajaraja-short", (1080, 1920), "c5_ts1_rajaraja", ["c5_f01_thanjavur", "c5_f02_field_lingam"],
     dict(top="ராஜராஜ சோழர்", hook="எங்கே உறங்குகிறார்?", sub="உடையாளூர் லிங்கத்தின் மர்மம்", qmark=False)),
    ("chola5-moovar-short", (1080, 1920), "c5_ts2_moovar", ["c5_f13_moovar"],
     dict(top="மூன்று கோயில் கட்டினார்…", number="3… 2", hook="மூன்றாவது எங்கே?", sub="கொடும்பாளூர் மூவர் கோயில்", qmark=True)),
    ("chola5-paluvettaraiyar-short", (1080, 1920), "c5_ts3_paluvettaraiyar", ["c5_f11_twin"],
     dict(top="பொன்னியின் செல்வனின்", hook="பழுவேட்டரையர் உண்மையா?", sub="ராஜராஜ சோழரின் ரத்த உறவு!", qmark=False)),
]


def main():
    cfg = json.load(open("config_doc.json", encoding="utf-8"))
    ready = F + "c5_thumb_bg.jpg"
    if os.path.exists(ready):  # the user's finished Flow thumbnail: use as is (no second layer of text)
        from PIL import Image, ImageDraw, ImageFont
        from pipeline.visuals import _cover_crop
        im = _cover_crop(Image.open(ready).convert("RGB"), 1280, 720, bias_y=0.5)
        d = ImageDraw.Draw(im)
        bf = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "palab.ttf"), 1280 // 48)
        bw = d.textbbox((0, 0), "ASCENSION", font=bf)[2]
        bx, by = 1280 - bw - 38, 18
        d.text((bx, by), "ASCENSION", font=bf, fill=(255, 205, 40), stroke_width=2, stroke_fill=(0, 0, 0))
        d.rectangle([bx, by + bf.size + 6, bx + bw, by + bf.size + 9], fill=(255, 205, 40))
        os.makedirs("output/chola-5-temples", exist_ok=True)
        im.save("output/chola-5-temples/chola-5-temples.thumb.jpg", quality=95)
        print("output/chola-5-temples/chola-5-temples.thumb.jpg from c5_thumb_bg.jpg (as is)")
    for slug, size, bg, photos, text in THUMBS:
        if slug == "chola-5-temples" and os.path.exists(ready):
            continue
        imgs = [F + bg + ".jpg"] if os.path.exists(F + bg + ".jpg") else [F + p + ".jpg" for p in photos]
        out = f"output/{slug}/{slug}.thumb.jpg"
        make_hook_thumbnail(imgs, out, cfg, size=size, **text)
        print(out, "from", [os.path.basename(i) for i in imgs])


if __name__ == "__main__":
    main()
