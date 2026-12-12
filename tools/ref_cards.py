r"""Cards + chips for the Thirukkadaiyur edit style. Real Tamil shaping: Pillow draws only shapes/textures, ALL Tamil text goes through ffmpeg libass.
Full-frame cards (1920x1080 png):  stone_name, stone_claim, split_vs, timeline   -> card(kind, out_png, **kw)
Overlays (ASS events over a still/map): chip (top-left category), ai_tag (top-right), credit, year_chip, number_pop, chapter -> Overlay().<fn>(t0, t1, ...)
    ov = Overlay(); ov.chip(0, 3, "மரபு"); ov.ai_tag(0, 3); ov.year_chip(5, 8, "கி.பி. 1025"); ov.write("work/_ov.ass")  then burn with ffmpeg ass=
"""
import glob, os, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))
os.environ["PATH"] = os.pathsep.join(FF) + os.pathsep + os.environ["PATH"]
W, H = 1920, 1080
# ASS colours are BGR: d4af37 gold = &H0037AFD4, f5e9d8 cream = &H00D8E9F5, orange chip = &H00157FF0
_FMT = ("Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,"
        "ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n")
_STYLES = [
    "Title,Noto Serif Tamil,104,&H0037AFD4,&H0037AFD4,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,3,2,5,0,0,0,1",
    "Small,Noto Sans Tamil,56,&H00D8E9F5,&H00D8E9F5,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,1,5,0,0,0,1",
    "Mid,Noto Sans Tamil,78,&H00D8E9F5,&H00D8E9F5,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,2,5,0,0,0,1",
    "Gold,Noto Sans Tamil,70,&H0037AFD4,&H0037AFD4,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,2,5,0,0,0,1",
    "Chip,Noto Sans Tamil,40,&H00FFFFFF,&H00FFFFFF,&H00157FF0,&H00157FF0,1,0,0,0,100,100,0,0,3,10,0,7,48,0,46,1",
    "Tag,Noto Sans Tamil,32,&H00E8E8E8,&H00E8E8E8,&H00000000,&H00000000,0,0,0,0,100,100,0,0,3,7,0,9,48,48,46,1",
    "Year,Noto Serif Tamil,58,&H00D8E9F5,&H00D8E9F5,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,2,9,0,60,110,1",
    "Pop,Noto Sans Tamil,150,&H0037AFD4,&H0037AFD4,&H00000000,&H00000000,1,6,3,0,100,100,0,0,1,6,3,5,0,0,0,1",
    "Chap,Noto Serif Tamil,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,4,3,5,0,0,0,1",
    "ChapS,Noto Sans Tamil,54,&H0037AFD4,&H0037AFD4,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,3,2,5,0,0,0,1",
]
HEAD = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
        + _FMT + "".join("Style: " + s + "\n" for s in _STYLES)
        + "\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n")


def _t(s):
    s = max(0.0, s)
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def stone_bg(seed=1):
    """Dark sandstone-brick wall with soft light, like the reference text cards."""
    rng = np.random.default_rng(seed)
    img = np.zeros((H, W, 3), np.float32) + np.array([88, 84, 78], np.float32)
    img += rng.normal(0, 5, (H, W, 1)).astype(np.float32)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    bh, bw = 90, 220
    for r in range(0, H // bh + 2):
        y = r * bh
        d.line([(0, y), (W, y)], fill=(52, 50, 46), width=4)
        off = (r % 2) * bw // 2
        for x in range(-off, W, bw):
            d.line([(x, y), (x, y + bh)], fill=(52, 50, 46), width=4)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    light = 0.78 + 0.22 * np.clip(1 - (xx + yy * 0.6) / (W * 1.1), 0, 1)
    vig = 1 - 0.45 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    return Image.fromarray(np.clip(a * (light * vig)[:, :, None], 0, 255).astype(np.uint8))


def _ass_png(bg, events, out, shapes=None):
    tmp = os.path.join(ROOT, "work", "_card")
    os.makedirs(tmp, exist_ok=True)
    if shapes:
        shapes(ImageDraw.Draw(bg))
    bg.save(os.path.join(tmp, "bg.png"))
    body = "".join(f"Dialogue: 0,0:00:00.00,0:00:05.00,{s},,0,0,0,,{t}\n" for s, t in events)
    open(os.path.join(tmp, "c.ass"), "w", encoding="utf-8").write(HEAD + body)
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/_card/bg.png", "-vf", "ass=work/_card/c.ass:fontsdir=fonts",
                        "-frames:v", "1", "-update", "1", "work/_card/o.png"], capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        raise RuntimeError(r.stderr[-600:])
    shutil.move(os.path.join(tmp, "o.png"), out)
    return out


def card(kind, out, seed=1, **k):
    bg = stone_bg(seed)
    cx, cy = W // 2, H // 2
    if kind == "stone_name":        # label + the name in a gold box
        def sh(d):
            d.rectangle([cx - 600, cy - 90, cx + 600, cy + 90], fill=(40, 36, 28), outline=(212, 175, 55), width=5)
        ev = [("Small", r"{\pos(960,360)}" + k["label"]), ("Title", r"{\pos(960,%d)}" % (cy + 6) + k["name"])]
        if k.get("note"):
            ev.append(("Small", r"{\pos(960,760)}{\alpha&H50&}" + k["note"]))
        return _ass_png(bg, ev, out, sh)
    if kind == "stone_claim":       # lines = [red small, white big, green small, (gold boxed)]
        L = k["lines"]
        ev = [("Small", r"{\pos(960,360)}{\1c&H8C8CFF&}" + L[0]), ("Mid", r"{\pos(960,470)}" + L[1])]
        if len(L) > 2:
            ev.append(("Small", r"{\pos(960,580)}{\1c&H90D8A8&}" + L[2]))
        if len(L) > 3:
            ev.append(("Gold", r"{\pos(960,708)}" + L[3]))

        def sh(d):
            if len(L) > 3:
                d.rectangle([cx - 760, 650, cx + 760, 760], fill=(40, 36, 28), outline=(212, 175, 55), width=4)
        return _ass_png(bg, ev, out, sh)
    if kind == "split_vs":          # brown half | green half
        def sh(d):
            d.rectangle([cx, 0, W, H], fill=(42, 92, 74))
            d.line([(cx, 0), (cx, H)], fill=(212, 175, 55), width=3)
        ev = [("Title", r"{\pos(480,470)}" + k["a"]), ("Small", r"{\pos(480,570)}" + k["a_sub"]),
              ("Title", r"{\pos(1440,470)}" + k["b"]), ("Small", r"{\pos(1440,570)}" + k["b_sub"])]
        return _ass_png(bg, ev, out, sh)
    if kind == "timeline":          # points = [(year_or_label, caption), ...]
        P = k["points"]
        xs = [round(220 + i * (W - 440) / max(1, len(P) - 1)) for i in range(len(P))]

        def sh(d):
            d.line([(xs[0], 560), (xs[-1], 560)], fill=(212, 175, 55), width=4)
            for x in xs:
                d.ellipse([x - 12, 548, x + 12, 572], fill=(212, 175, 55))
        ev = []
        for x, (yr, lb) in zip(xs, P):
            ev += [("Small", r"{\pos(%d,500)}{\fs46}" % x + yr), ("Small", r"{\pos(%d,625)}{\fs40}" % x + lb)]
        return _ass_png(bg, ev, out, sh)
    raise ValueError(kind)


class Overlay:
    """ASS events burned over still/map shots. Times in seconds on the video clock."""
    def __init__(self):
        self.ev = []

    def _a(self, st, a, b, txt):
        self.ev.append(f"Dialogue: 1,{_t(a)},{_t(b)},{st},,0,0,0,,{txt}\n")

    def chip(self, a, b, text):         # மரபு / கோயில் தகவல் / இன்றும் நடப்பது / கல்வெட்டு (top-left)
        self._a("Chip", a, b, " " + text + " ")

    def ai_tag(self, a, b, text="AI சித்தரிப்பு"):   # top-right on AI stills
        self._a("Tag", a, b, " " + text + " ")

    def credit(self, a, b, text):       # "உண்மைப் படம்: Wikimedia Commons"
        self._a("Tag", a, b, " " + text + " ")

    def year_chip(self, a, b, text):    # top-right under the tag, on map shots
        self._a("Year", a, b, r"{\fad(150,0)}" + text)

    def number_pop(self, a, b, text):   # "16 வயது" big number over a still
        self._a("Pop", a, b, r"{\pos(960,300)\fad(120,120)}" + text)

    def chapter(self, a, b, num, title):
        self._a("Chap", a, b, r"{\pos(960,500)\fad(200,200)}" + num)
        self._a("ChapS", a, b, r"{\pos(960,610)\fad(200,200)}" + title)

    def write(self, path):
        open(path, "w", encoding="utf-8").write(HEAD + "".join(self.ev))
