r"""Clean two Flow photos for the Chola temples video that came back with fake, half-readable Tamil-like letters
(Tamil viewers read them as nonsense). Sources are the user's untouched downloads in flow/_original_downloads.
- c5_f23_inscription_wall: big garbled "inscription" across the right-hand wall -> cropped to the shrine doorway, the wall beside it softened
- c5_f09_inscription: carved letters half readable -> softened so they read as worn stone

    .venv\Scripts\python tools\c5_fix_assets.py
"""
import glob

from PIL import Image, ImageFilter

F = "output/chola-5-temples/flow/"


def orig(name):
    return sorted(glob.glob(F + "_original_downloads/*" + name + ".jpg*"))[-1]


im = Image.open(orig("c5_f23_inscription_wall")).convert("RGB")
w, h = im.size
cw = int(w * 0.55)
ch = int(cw * 9 / 16)
y0 = (h - ch) // 2
im = im.crop((0, y0, cw, y0 + ch)).resize((1920, 1080), Image.LANCZOS)
wall = (1180, 0, 1920, 1080)  # the lettered wall beside the doorway: soften to weathered, unreadable stone
reg = im.crop(wall).filter(ImageFilter.GaussianBlur(16))
mask = Image.new("L", reg.size, 0)
mask.paste(255, (60, 0, reg.size[0], reg.size[1]))
im.paste(reg, wall[:2], mask.filter(ImageFilter.GaussianBlur(30)))
im.save(F + "c5_f23_inscription_wall.jpg", quality=95)

im = Image.open(orig("c5_f09_inscription")).convert("RGB")
w, h = im.size
box = (int(w * 0.08), int(h * 0.30), int(w * 0.92), int(h * 0.72))
reg = im.crop(box).filter(ImageFilter.GaussianBlur(9))
mask = Image.new("L", reg.size, 0)
m = int(min(reg.size) * 0.15)
mask.paste(255, (m, m, reg.size[0] - m, reg.size[1] - m))
im.paste(reg, box[:2], mask.filter(ImageFilter.GaussianBlur(m / 2)))
im.save(F + "c5_f09_inscription.jpg", quality=95)
print("fixed c5_f23_inscription_wall (cropped), c5_f09_inscription (softened)")
