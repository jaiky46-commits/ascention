import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from tk_cover import make_cover
P = r"D:\Claude Project\Ayyappan\sabarimala-price-short"
make_cover(P + r"\price_cover.png", (1080, 1920), "", "சபரிமலை", P + r"\sabarimala-price-short-cover.jpg", bias_x=0.3, bias_y=0.5,
           hook_lines=["1976-ல் எப்படி", "இருந்தது?!"], fs_scale=0.9)
