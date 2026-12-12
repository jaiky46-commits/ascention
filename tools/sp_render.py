r"""Parthasarathy new Shorts renderer (wraps tools\kdd_short_render.py; pictures = flow_clean stills of the long video, voice = omni male).

    .venv\Scripts\python tools\pt_new_render.py <1> [--check|--cover]
1 = part1-short-4 (Bharati), 2 = part1-short-5 (Vivekananda), 3 = part2-short-4 (boon riddle), 4 = part2-short-5 (stone/yali).
"""
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import kdd_short_render as K  # noqa: E402  (reads sys.argv[1] as the Short id, chdir ROOT)
from sp_short_data import SHORTS  # noqa: E402

SID = K.SID
SH = SHORTS[int(SID)]
PERU = r"D:\Claude Project\Perumal"
SRC = os.path.join(ROOT, "output", "Ascention", "Completed", "sarangapani-pathala-srinivasan")
K.PROJ = os.path.join(PERU, SH["slug"])
K.SLUG = SH["slug"]
K.D = f"output/Ascention/{K.SLUG}"
K.OUT = K.PROJ
K.CLIP_TAG = "AI சித்தரிப்பு · கலைஞரின் கற்பனை"
K.CARD_TEXT = {"end": ("முழு வீடியோ: இணைப்பில்", "▶"), "logo": ("Ascension", "The Sacred Journey - சப்ஸ்கிரைப்")}


def S(key):
    kind, n = key
    pat = os.path.join(SRC, "flow", f"ps_{n:02d}.jpg") if kind == "f" else os.path.join(SRC, "photos", f"ps_p{n:02d}_*.jpg")
    g = glob.glob(pat)
    if not g:
        raise SystemExit(f"MISSING PICTURE {key}")
    return g[0]


def spec():
    rows = []
    for cue, (key, fx) in sorted(SH["pics"].items()):
        rows.append((cue, cue, "still", S(key), dict(fx=fx, tag=(key[0] == "f"), z=0.06)))
    rows.append((12, 12, "card", None, dict(style="end")))
    rows.append((13, 13, "card", None, dict(style="logo")))
    return rows


def make_cover(cfg, title):
    from tk_cover import make_cover as mc
    k, n, bx = SH["cover_pic"]
    out = os.path.join(K.OUT, f"cover_{K.SLUG}_1080x1920.jpg")
    mc(S((k, n)), (1080, 1920), title, "கும்பகோணம்", out, bias_x=bx, bias_y=0.5, hook_lines=SH["hook"], fs_scale=0.88)
    print("cover ->", out)


K.spec = spec
K.make_cover = make_cover
K.load_cover_text = lambda: SH["cover"]

if __name__ == "__main__":
    K.main()
