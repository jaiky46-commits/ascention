"""Part 2 thumbnails v2, in the style of the user's reference (salmon capsule badge '108 திவ்ய தேசம்', thin gold rule, big white
headline with brown outline, tight rich close-up).  Run: PATH=.venv\\Scripts;%PATH%  .venv\\Scripts\\python.exe _make_covers_v2.py
(Tamil only shapes correctly with the venv python + its Scripts folder on PATH.)  Old v1 files are NOT touched."""
import os
os.chdir("C:/Users/Radhika/Mana_Vizhippunarvu")
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
D = "output/Ascention/sarangapani-pathala-story-short"
F = lambda n, s: ImageFont.truetype("fonts/" + n, s)
SALMON = (246, 140, 112); INK = (28, 14, 8); WHITE = (255, 255, 255); BROWN = (96, 40, 14); GOLD = (214, 170, 80)


def grad_mask(w, h, fn):
    m = Image.new("L", (w, h)); px = m.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = int(255 * min(1, max(0, fn(x / w, y / h))))
    return m


def darken(im, fn, strength=0.88):
    m = grad_mask(*im.size, lambda x, y: fn(x, y) * strength)
    return Image.composite(Image.new("RGB", im.size, (4, 8, 12)), im, m)


def fit(d, t, fn, s, mw):
    while s > 24 and d.textbbox((0, 0), t, font=F(fn, s))[2] > mw:
        s -= 4
    return F(fn, s)


def capsule(d, t, x, y, size, anchor="l"):
    f = F("NotoSansTamil-Bold.ttf", size); b = d.textbbox((0, 0), t, font=f)
    pw, ph = int(size * .75), int(size * .34); bw, bh = b[2] - b[0] + 2 * pw, b[3] - b[1] + 2 * ph
    if anchor == "c": x = x - bw / 2
    d.rounded_rectangle([x, y, x + bw, y + bh], radius=bh // 2, fill=SALMON)
    d.text((x + pw, y + ph - b[1]), t, font=f, fill=INK)
    return x, y, bw, bh


def headline(d, lines, x, y, size, mw, anchor="c"):
    fs = min((fit(d, l, "NotoSansTamil-Bold.ttf", size, mw) for l in lines), key=lambda f: f.size)
    lh = int(fs.size * 1.28); st = max(5, fs.size // 10)
    for l in lines:
        w = d.textbbox((0, 0), l, font=fs)[2]
        px = x - w / 2 if anchor == "c" else x
        d.text((px + 3, y + 5), l, font=fs, fill=(0, 0, 0), stroke_width=st, stroke_fill=(0, 0, 0))   # soft drop shadow
        d.text((px, y), l, font=fs, fill=WHITE, stroke_width=st, stroke_fill=BROWN)
        y += lh
    return y


def brand(d, w, h):
    f = ImageFont.truetype(r"C:\Windows\Fonts\palab.ttf", max(18, w // 50)); t = "ASCENSION"
    bw = d.textbbox((0, 0), t, font=f)[2]
    d.text((w - bw - int(w * .03), int(h * .025)), t, font=f, fill=(255, 205, 40), stroke_width=2, stroke_fill=(0, 0, 0))


def src(name):
    return ImageEnhance.Contrast(ImageEnhance.Color(Image.open("output/Ascention/Completed/sarangapani-pathala-srinivasan/flow/"+name).convert("RGB")).enhance(1.15)).enhance(1.05)


def long_thumb(name, shift, scale_h, headline_lines, out, hsize=104, top=40, cap="பத்மநாபசுவாமி கோயில்"):
    global CAP
    CAP = cap
    W, H = 1280, 720
    im = src(name); w, h = im.size
    k = scale_h / h; fg = im.resize((round(w * k), scale_h), Image.LANCZOS)
    bg = fg.resize((W, H)).filter(ImageFilter.GaussianBlur(30))
    can = bg.copy(); can.paste(fg, (shift, H - scale_h))
    can = darken(can, lambda x, y: max(0, .62 - x) / .62)           # dark left column for the text
    d = ImageDraw.Draw(can)
    capsule(d, CAP, 46, top, 44)
    d.line([(46, top + 98), (46 + 560, top + 98)], fill=GOLD, width=3)
    headline(d, headline_lines, 46, top + 124, hsize, 600, "l")
    brand(d, W, H)
    can.save(f"{D}/{out}", quality=93)


def short_cover(name, cx, lines, out, hsize=112, ww=1000, cap=None):
    global CAP
    CAP = cap or "பத்மநாபசுவாமி"
    W, H = 1080, 1920
    im = src(name); w, h = im.size
    box = (cx - ww // 2, 0, cx + ww // 2, h)
    crop = im.crop((max(0, box[0]), 0, min(w, box[2]), h))
    bg = crop.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    fgh = round(crop.size[1] * W / crop.size[0])        # keep the true aspect, never stretch
    fg = crop.resize((W, fgh), Image.LANCZOS)
    can = bg.copy(); can.paste(fg, (0, H - fgh))
    can = darken(can, lambda x, y: max(0, .42 - y) / .42 * .95)                       # dark top band for the text
    d = ImageDraw.Draw(can)
    capsule(d, CAP, W / 2, 215, 64, "c")
    d.line([(90, 372), (W - 90, 372)], fill=GOLD, width=4)
    headline(d, lines, W / 2, 400, hsize, 940, "c")
    can.save(f"{D}/{out}", quality=93)


short_cover("ps_02.jpg", 1500, ["பெருமாள் ஏன்", "ஒளிந்தார்?!"], "cover_1080x1920.jpg", ww=1250, cap="சாரங்கபாணி கோயில்")
print("ok")
