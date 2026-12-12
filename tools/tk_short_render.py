r"""Thirukkadaiyur Shorts renderer: reuses tools\kdd_short_render.py (1080x1920, steady zoom/pan, 0.4 s dissolves, word-timed .ta captions, music bed)
with Thirukkadaiyur pictures cut from the user's long video (stills\t<sec>.jpg, captions cropped out).

    .venv\Scripts\python tools\tk_short_render.py <1|2|3|4>  [--check|--cover]
"""
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import kdd_short_render as K  # noqa: E402  (reads sys.argv[1] as the Short id, chdir ROOT)
from tk_shorts_data import SHORTS  # noqa: E402

PROJ = r"D:\Claude Project\Perumal\thirukkadaiyur"
SID = K.SID
K.PROJ = PROJ
K.SLUG = f"thirukkadaiyur-short-{SID}"
K.D = f"output/Ascention/{K.SLUG}"
K.OUT = os.path.join(PROJ, f"short-{SID}")
K.CLIP_TAG = "AI சித்தரிப்பு · கலைஞரின் கற்பனை"
K.CARD_TEXT = {"end": ("முழு வீடியோ: இணைப்பில்", "▶"), "logo": ("Ascension", "The Sacred Journey - சப்ஸ்கிரைப்")}
STILLS = os.path.join(PROJ, "stills")


def S(t):
    p = os.path.join(STILLS, f"t{t}.jpg")
    if not os.path.exists(p):
        raise SystemExit(f"MISSING PICTURE {p}")
    return p


def still(t, fx, tag=True, **kw):
    o = dict(fx=fx, tag=tag, z=0.06)
    o.update(kw)
    return o


END = (12, 12, "card", None, dict(style="end"))
LOGO = (13, 13, "card", None, dict(style="logo"))


def card(i, style, **kw):
    return (i, i, "card", None, dict(style=style, **kw))


def spec():
    r = lambda i, t, fx, **kw: (i, i, "still", S(t), still(t, fx, **kw))  # noqa: E731
    d = {
        "1": [r(0, 93, (0.45, 0.68)), r(1, 87, (0.3, 0.75)), r(2, 84, (0.35, 0.65)), r(3, 66, (0.35, 0.65)), r(4, 75, (0.45, 0.55)),
              r(5, 99, (0.48, 0.52)), r(6, 102, (0.5, 0.6)), r(7, 105, (0.5, 0.3)), r(8, 108, (0.6, 0.68)),
              r(9, 309, (0.4, 0.6), tag=False), card(10, "rings"), r(11, 117, (0.48, 0.52)), END, LOGO],
        "2": [r(0, 384, (0.45, 0.55)), r(1, 378, (0.4, 0.6), tag=False), card(2, "glow"), r(3, 375, (0.45, 0.55)), r(4, 387, (0.4, 0.55)),
              card(5, "rings"), r(6, 393, (0.4, 0.6)), card(7, "night"), r(8, 408, (0.3, 0.45)), r(9, 156, (0.7, 0.8), tag=False),
              r(10, 162, (0.45, 0.55), tag=False), r(11, 411, (0.6, 0.75)), END, LOGO],
        "3": [r(0, 477, (0.55, 0.65)), r(1, 417, (0.48, 0.52)), r(2, 435, (0.45, 0.55)), r(3, 429, (0.48, 0.52)), r(4, 432, (0.4, 0.6)),
              r(5, 453, (0.48, 0.52)), r(6, 471, (0.55, 0.75)), r(7, 468, (0.48, 0.52)), r(8, 489, (0.45, 0.6)), card(9, "glow"),
              r(10, 498, (0.48, 0.52)), r(11, 510, (0.4, 0.6)), END, LOGO],
        "4": [r(0, 255, (0.35, 0.55)), r(1, 276, (0.35, 0.65), tag=False), card(2, "glow", word="உதய சந்திரன்\\Nஅமுதகன்"), r(3, 240, (0.6, 0.8)),
              card(4, "rings"), r(5, 261, (0.4, 0.6)), r(6, 267, (0.3, 0.7)), r(7, 297, (0.45, 0.65)), r(8, 309, (0.4, 0.6), tag=False),
              card(9, "night"), r(10, 159, (0.45, 0.55), tag=False), card(11, "glow", word="?"), END, LOGO],
    }
    return d[SID]


COVER = {"1": 105, "2": 387, "3": 468, "4": 261}


HOOK_LINES = {"1": ["எமன் வந்தும்", "ஓடவில்லை?!"], "2": ["பெயருக்குள்", "ஒரு குடம்?!"], "3": ["அமாவாசையில்", "பௌர்ணமி?!"], "4": ["கல்லில் ஒரு", "வணிகர்?!"]}
COVER_BX = {"1": 0.2, "2": 0.43, "3": 0.5, "4": 0.5}


def make_cover(cfg, title):
    from tk_cover import make_cover as mc
    out = os.path.join(K.OUT, f"cover_short-{SID}_1080x1920.jpg")
    mc(S(COVER[SID]), (1080, 1920), title, "திருக்கடையூர்", out, bias_x=COVER_BX[SID], bias_y=0.5, hook_lines=HOOK_LINES[SID], fs_scale=0.88)
    print("cover ->", out)


K.spec = spec
K.make_cover = make_cover
K.load_cover_text = lambda: SHORTS[int(SID)]["cover"]

if __name__ == "__main__":
    K.main()
