r"""Nageswaraswamy / Thiruparankundram Shorts renderer (wraps kdd_short_render). .venv\Scripts\python tools\ns_short_render.py <1|2> [--check|--cover]
Pictures: real photographs from assets\images (ng_*.jpg), no AI tag."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import kdd_short_render as K  # noqa: E402
from ns_shorts_data import SHORTS  # noqa: E402

PROJ = r"D:\Claude Project\Ascension\new-shorts-2026-11-06"
SID = K.SID
K.PROJ = PROJ
K.SLUG = SHORTS[int(SID)]["slug"]
K.D = f"output/Ascention/{K.SLUG}"
K.OUT = os.path.join(PROJ, f"short-{SID}")
K.CLIP_TAG = "AI சித்தரிப்பு · கலைஞரின் கற்பனை"
K.CARD_TEXT = {"end": ("முழு வீடியோ: இணைப்பில்", "▶"), "logo": ("Ascension", "The Sacred Journey - சப்ஸ்கிரைப்")}
IMG = os.path.join(ROOT, "assets", "images")


def P(n):
    p = os.path.join(IMG, "ng_" + n + ".jpg")
    if not os.path.exists(p):
        raise SystemExit(f"MISSING PICTURE {p}")
    return p


TPF = os.path.join(ROOT, "output", "Completed", "thiruparankundram", "flow")


def T(n):
    p = os.path.join(TPF, "tpl_" + n + ".jpg")
    if not os.path.exists(p):
        raise SystemExit(f"MISSING PICTURE {p}")
    return p


def spec():
    from a10_data import NEW
    if int(SID) in NEW:
        N = NEW[int(SID)]
        rows = []
        for a, b, n, fx, ai in N["pics"]:
            import glob
            if os.path.isabs(n):
                g = [n] if os.path.exists(n) else []
            else:
                g = sorted(glob.glob(os.path.join(N["pic_dir"], n + ".*")) + glob.glob(os.path.join(N["pic_dir"], n + "_*")))
                g = [x for x in g if x.lower().endswith((".jpg", ".png"))]
            if not g:
                raise SystemExit(f"MISSING PICTURE {n} in {N['pic_dir']}")
            p = g[0]
            rows.append((a, b, "still", p, dict(fx=fx, fy=0.5, z=0.07, tag=ai)))
        last = N["pics"][-1][1]
        return rows + [(last + 1, last + 1, "card", None, dict(style="end")), (last + 2, last + 2, "card", None, dict(style="logo"))]
    AI = "AI சித்தரிப்பு · கலைஞரின் கற்பனை"
    t = lambda a, b, n, fx, fy=0.5, ai=True, **kw: (a, b, "still", T(n), dict(fx=fx, fy=fy, z=0.07, tag=ai, **kw))  # noqa: E731
    if SID == "2":
        return [t(0, 1, "demon_cave", (0.3, 0.75)), t(2, 2, "nakkeerar", (0.4, 0.5)), t(3, 4, "pond_leaf", (0.3, 0.65)),
                t(5, 5, "ancient_hill", (0.45, 0.55)), t(6, 6, "tamil_brahmi", (0.4, 0.6), ai=False), t(7, 8, "shiva_hill", (0.5, 0.5)),
                t(9, 9, "murugan_worship", (0.5, 0.5)), t(10, 10, "poem_scroll", (0.3, 0.6)), t(11, 11, "madurai_procession", (0.45, 0.55)),
                (12, 12, "card", None, dict(style="end")), (13, 13, "card", None, dict(style="logo"))]
    r = lambda i, n, fx, fy=0.5, **kw: (i, i, "still", P(n), dict(fx=fx, fy=fy, z=0.07, **kw))  # noqa: E731
    d = {
        "1": [r(0, "u_courtyard_gopuram", (0.45, 0.55)), r(1, "u_mandapam_nandi_view", (0.4, 0.6)), r(2, "inscription_wall", (0.5, 0.5), 0.45),
              r(3, "mandapam", (0.35, 0.65)), r(4, "vimana_side", (0.5, 0.5), 0.55), r(5, "u_gopuram_front", (0.45, 0.55), 0.4),
              r(6, "gopuram_east", (0.4, 0.6), 0.4), r(7, "vimana", (0.5, 0.5), 0.55), r(8, "figures_pair", (0.25, 0.75), 0.45),
              r(9, "chariot_wheel_horse", (0.45, 0.6), 0.55), r(10, "u_sanctum_deity_lamps", (0.5, 0.5), 0.45),
              (11, 11, "card", None, dict(style="end")), (12, 12, "card", None, dict(style="logo"))],
    }
    return d[SID]


COVER = {"1": "figures_pair"}
HOOK = {"1": ["கோயிலில்", "பள்ளியா?!"], "2": ["ஆயிரமாவது", "ஆள்?!"]}


def make_cover(cfg, title):
    from tk_cover import make_cover as mc
    out = os.path.join(K.OUT, f"cover_short-{SID}_1080x1920.jpg")
    from a10_data import NEW
    if int(SID) in NEW:
        N = NEW[int(SID)]
        import glob
        cp = N["cover_pic"]
        if not os.path.exists(cp):
            cp = sorted(glob.glob(os.path.splitext(cp)[0] + "*"))[0]
        mc(cp, (1080, 1920), title, N["place"], out, bias_x=N["bias_x"], bias_y=0.4, hook_lines=N["hook"], fs_scale=N.get("fs", 0.88), lift=(N.get("lift", 170) if int(SID) >= 15 else 0))
        print("cover ->", out)
        return
    base, place, bx = (P(COVER[SID]), "கும்பகோணம்", 0.0) if SID == "1" else (T("demon_cave"), "திருப்பரங்குன்றம்", 0.78)
    mc(base, (1080, 1920), title, place, out, bias_x=bx, bias_y=0.4, hook_lines=HOOK[SID], fs_scale=0.88)
    print("cover ->", out)


K.spec = spec
K.make_cover = make_cover
K.load_cover_text = lambda: SHORTS[int(SID)]["cover"]
if __name__ == "__main__":
    K.main()
