import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tk_cover import make_cover
F = r"D:\Claude Project\Ascension\yali-part1\Flow"
base = glob.glob(os.path.join(F, "zz06*dc4a2c4f.jpg"))[0]
make_cover(base, (1080, 1920), "புலியே நடுங்கும்?!", "யாளி", r"D:\Claude Project\Ascension\yali-part1-short-1\cover_short-1_1080x1920.jpg", bias_x=0.5, bias_y=0.5, hook_lines=["புலியே", "நடுங்கும்?!"], fs_scale=0.88, lift=120)
print("ok")
