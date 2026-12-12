import glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from tk_cover import make_cover
F = r"D:\Claude Project\Ascension\murugan-thirukalyanam\Flow"
def f(h): return glob.glob(os.path.join(F, f"*{h}*.jpg"))[0]
O = r"D:\Claude Project\Ascension\murugan-thirukalyanam"
make_cover(f("b1721be2"), (1280, 720), "வேடன்? மரம்? யானை?!", "முருகன் திருக்கல்யாணம்", os.path.join(O, "murugan-thirukalyanam.thumb.jpg"), bias_x=0.5, bias_y=0.4)
make_cover(f("385630a3"), (1280, 720), "கடவுளே மிரட்டினார்?!", "முருகன் திருக்கல்யாணம்", os.path.join(O, "murugan-thirukalyanam.thumb.alt1.jpg"), bias_x=0.5, bias_y=0.4)
S = r"D:\Claude Project\Ascension\murugan-thirukalyanam-short-1"
make_cover(f("3418d846"), (1080, 1920), "யானையான கணபதி?!", "திருக்கல்யாணம்", os.path.join(S, "cover_short-1_1080x1920.jpg"), bias_x=0.5, bias_y=0.5, lift=120, hook_lines=["யானையான", "கணபதி?!"], fs_scale=0.88)
print("ok")
