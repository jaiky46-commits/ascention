"""Ep2 thumbnail A: TOO EARLY? (matches the Ep2 Shorts). Reuses cosmic_thumbs helpers."""
import sys; sys.path.insert(0, "tools")
import cosmic_thumbs as c
t = c.backdrop(c2=(30, 20, 70), glow=(160, 110, 255), gx=0.7)
crib = c.cutout(c.find(f"{c.CH}/ep02-the-impossible-galaxies/flow_images/Galaxy_sitting_in_baby_crib*.jpg"), tol=26)
c.paste_fit(t, crib, 960, 370, 660)
c.text(t, ["TOO", "EARLY?"], 50, 80, 200, [(255, 255, 255, 255), (255, 183, 77, 255)], stroke=12, gap=0.95)
c.badge(t, "290 MILLION YEARS IN", 54, 600, 32)
for p in (f"{c.OUT}/ep02_thumbnail_A.jpg", f"{c.CH}/ep02-the-impossible-galaxies/ep02_thumbnail.jpg"):
    t.convert("RGB").save(p, quality=93)
