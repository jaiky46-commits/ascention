"""Ep3 thumbnail: BURIED PLANET? (cut-away Earth with the two blobs). Reuses cosmic_thumbs helpers."""
import sys; sys.path.insert(0, "tools")
import cosmic_thumbs as c
from PIL import Image
E3 = f"{c.CH}/ep03-the-planet-inside-you"
def build(img, a, b, badge, outname, gx=0.7, size=190, cx=960):
    t = c.backdrop(c2=(40, 20, 28), glow=(255, 150, 60), gx=gx)
    sub = c.cutout(c.find(f"{E3}/flow_images/{img}*"), tol=30)
    c.paste_fit(t, sub, cx, 370, 600)
    c.text(t, [a, b], 50, 80, size, [(255, 255, 255, 255), (255, 183, 77, 255)], stroke=12, gap=0.95)
    c.badge(t, badge, 54, 580, 32)
    t.convert("RGB").save(f"{E3}/{outname}", quality=93)
build("31_", "BURIED", "PLANET?", "UNDER YOUR FEET", "ep03_thumbnail.jpg")
build("17_", "GOLD =", "A CRASH?", "DEAD STARS COLLIDING", "ep03_thumbnail_B_gold.jpg", size=180, cx=1040)
