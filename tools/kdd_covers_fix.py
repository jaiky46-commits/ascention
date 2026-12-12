import os, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0], "1"]
import kdd_short_render as K
from tk_cover import make_cover
P = K.PROJ
def bak(f):
    if os.path.exists(f) and not os.path.exists(f + ".bak_brokentamil"):
        shutil.copyfile(f, f + ".bak_brokentamil")
t = os.path.join(P, "kumbakonam-5-divya-desams.thumb.jpg"); bak(t)
make_cover(os.path.join(P, "thumb_base.jpg"), (1280, 720), "", "கும்பகோணம்", t, hook_lines=["ஐந்து கோயில்கள்,", "ஒரே குரல்?!"], fs_scale=0.9)
S = {"1": (["ஐந்து கோயில்கள்...", "ஒரே குரல்?!"], 0.5), "2": (["நதிக்குக்", "கோயிலா?!"], 0.5), "3": (["மணலே", "கூலியா?!"], 0.5)}
for n, (lines, bx) in S.items():
    o = os.path.join(P, f"short-{n}", f"cover_short-{n}_1080x1920.jpg"); bak(o)
    make_cover(K.st(K.COVER_PIC[n]), (1080, 1920), "", "கும்பகோணம் · 5 திவ்ய தேசம்", o, bias_x=bx, bias_y=0.4, hook_lines=lines, fs_scale=0.9)
print("ok")
