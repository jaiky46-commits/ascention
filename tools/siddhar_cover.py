r"""Siddhar / Bogar-series thumbnail: yellow title top, small sub-line (பகுதி –N), white hook bottom. Real Tamil shaping via libass.
Usage: python tools/siddhar_cover.py SRC.png OUT.jpg "போகர் 7000" "பகுதி –3" "hook?!" [--bx 0.9] [--tx 640] [--hx 640] [--tsize 120]
Auto-crops black letterbox bars; cover-fits to 1280x720 (bx = horizontal crop bias 0 left..1 right)."""
import sys, os, subprocess, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tk_cover
import numpy as np
from PIL import Image
ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("title"); ap.add_argument("sub"); ap.add_argument("hook")
ap.add_argument("--bx", type=float, default=0.9); ap.add_argument("--tx", type=int, default=640); ap.add_argument("--hx", type=int, default=640)
ap.add_argument("--sx", type=int, default=None); ap.add_argument("--sy", type=int, default=None)
ap.add_argument("--tsize", type=int, default=120); ap.add_argument("--hsize", type=int, default=88)
A = ap.parse_args()
W, H = 1280, 720
im = Image.open(A.src).convert("RGB")
g = np.asarray(im).mean(axis=(1, 2)); rows = np.where(g > 10)[0]
im = im.crop((0, rows[0], im.width, rows[-1] + 1))
img = tk_cover._cover_fit(im, W, H, A.bx, 0.5)
a = np.asarray(img).astype(np.float32) * np.array([1.06, 1.02, 0.96], np.float32)
y = np.linspace(0, 1, H)[:, None]
sh = np.clip((0.22 - y) / 0.22, 0, 1) ** 1.4 * 0.6 + np.clip((y - 0.78) / 0.22, 0, 1) ** 1.3 * 0.8
a = a * (1 - sh)[:, :, None]
cov = os.path.join(tk_cover.ROOT, "work", "_cov"); os.makedirs(cov, exist_ok=True)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(cov, "bg.png"))
Y = "&H0000E6FF"
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: T,Noto Sans Tamil,{A.tsize},{Y},{Y},&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,10,3,8,0,0,0,1
Style: P,Noto Sans Tamil,48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,5,0,8,0,0,0,1
Style: H,Noto Sans Tamil,{A.hsize},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,9,3,2,0,0,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
Dialogue: 0,0:00:00.00,0:00:05.00,T,,0,0,0,,{{\pos({A.tx},2)}}{A.title}
Dialogue: 0,0:00:00.00,0:00:05.00,P,,0,0,0,,{{\pos({A.sx if A.sx is not None else A.tx + 170},{A.sy if A.sy is not None else A.tsize + 25})}}{A.sub}
Dialogue: 0,0:00:00.00,0:00:05.00,H,,0,0,0,,{{\pos({A.hx},{H - 18})}}{A.hook}
"""
open(os.path.join(cov, "c.ass"), "w", encoding="utf-8").write(ass)
r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/_cov/bg.png", "-vf", "ass=work/_cov/c.ass:fontsdir=fonts", "-frames:v", "1", "-q:v", "2", os.path.abspath(A.out)],
                   capture_output=True, text=True, cwd=tk_cover.ROOT)
print(r.returncode, r.stderr[-400:])
