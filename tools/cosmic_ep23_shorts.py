"""Unsolved Universe teaser Shorts for Ep2 and Ep3 (2 each). Reuses cosmic_ep01_short.
    .venv\Scripts\python tools\cosmic_ep23_shorts.py [ep2a|ep2b|ep3a|ep3b ...]
Output: <episode>/short1 and short2 (mp4, en.srt, cover).
"""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cosmic_ep01_short as c
from PIL import Image, ImageDraw, ImageFont

CH = os.path.join(c.ROOT, "output", "new-explainer-channel", "cosmic-history")
E2 = os.path.join(CH, "ep02-the-impossible-galaxies"); E3 = os.path.join(CH, "ep03-the-planet-inside-you")

def f2(p): return glob.glob(os.path.join(E2, "flow_images", p + "*"))[0]
def r2(n): return os.path.join(E2, "real_images", n)
def r3(n): return os.path.join(E3, "real_images", n)

JOBS = {
 "ep2a": (E2, "short1", [
    ("July 2022. The most powerful telescope ever built releases its first picture.", r2("webb_mirror_cleanroom.jpg"), "real"),
    ("Within weeks, astronomers start whispering a sentence nobody expected: these galaxies should not exist.", f2("Astronomer_looking_at_glowing"), "cover"),
    ("They appear when the universe was only a few hundred million years old. Too early. Too big. Too bright.", f2("Galaxy_sitting_in_baby_crib"), "cover"),
    ("One of them already holds oxygen, an element made only inside stars that have lived and died.", f2("Glowing_oxygen_atom"), "cover"),
    ("Headlines asked: has the Big Bang just been broken?", f2("Balance_scale_with_galaxy"), "cover"),
    ("Other scientists said it was nothing. Both sides were looking at the same pictures.", f2("Scientists_facing_across_table"), "cover"),
    ("So how do you build a galaxy faster than the universe seems to allow? The answer is in the linked video.", f2("Cosmic_web_question_mark"), "cover"),
 ], dict(img=("Galaxy_sitting_in_baby_crib", "f2"), badge="WEBB'S SURPRISE", l1="TOO", l2="EARLY?!")),
 "ep2b": (E2, "short2", [
    ("While astronomers argued about early galaxies, Webb kept finding strange red dots.", f2("Red_dots_floating"), "cover"),
    ("Small. Compact. Very red. Hundreds of them.", f2("Telescopes_observing_distant_glow"), "cover"),
    ("At first, they looked like monster galaxies. Another impossible discovery.", f2("Milky_Way_spiral_with_marker"), "cover"),
    ("Then someone studied the light closely. And it did not look like stars at all.", f2("Brass_telescope_with_clock"), "cover"),
    ("If that is right, the biggest mystery about early galaxies may have been hiding something else entirely.", f2("Cosmic_fog_inside_wooden"), "cover"),
    ("And one object, only four hundred and seventy million years after the beginning, is far too big for its age.", f2("Three_black_holes_growing"), "cover"),
    ("So what are the little red dots? The full story is in the linked video.", f2("Spiral_galaxy_question_mark"), "cover"),
 ], dict(img=("Red_dots_floating", "f2"), badge="HUNDREDS FOUND", l1="RED", l2="DOTS?!")),
 "ep3a": (E3, "short1", [
    ("August seventeenth, twenty seventeen. Three detectors feel space itself stretch, by less than the width of a proton.", r3("blue_marble.jpg"), "cover"),
    ("A faint chirp climbs for a hundred seconds. And then, silence.", r3("hubble_deep.jpg"), "cover"),
    ("One point seven seconds later, a space telescope sees a flash of gamma rays, from the exact same spot.", r3("supernova_art.jpg"), "cover"),
    ("Within hours, every major telescope on Earth swings around to look.", r3("ngc4993.jpg"), "real"),
    ("What they found answered a question physics had been stuck on for sixty years. Where does gold come from?", r3("crab_nebula.jpg"), "cover"),
    ("The gold in your ring. The iron in your blood. Even the ground under your feet.", r3("africa_earth.jpg"), "cover"),
    ("So where did the stuff you are made of really come from? The full story is in the linked video.", r3("andromeda.jpg"), "cover"),
 ], dict(img=(r3("gw_merger_sim.jpg"), "path"), badge="60-YEAR MYSTERY", l1="WHO MADE", l2="GOLD?!")),
 "ep3b": (E3, "short2", [
    ("Four and a half billion years ago, something the size of Mars slammed into the young Earth.", r3("theia_impact.jpg"), "cover"),
    ("The Moon was born from the wreckage.", r3("earthrise.jpg"), "cover"),
    ("But there is a problem nobody has solved. The Moon's rocks look almost exactly like the Earth's.", r3("moon_rock.jpg"), "cover"),
    ("If a whole other world hit us, where did the rest of it go?", r3("protoplanetary_disk.jpg"), "cover"),
    ("In twenty twenty-three, a team studied earthquake waves travelling through our planet.", r3("mantle_plume.jpg"), "real"),
    ("And found two continent-sized blobs sitting on the core. One under Africa. One under the Pacific.", r3("africa_earth.jpg"), "cover"),
    ("What are they? The full story is in the linked video.", r3("pacific_earth.jpg"), "cover"),
 ], dict(img=(r3("theia_impact.jpg"), "path"), x=(r3("earth_interior.jpg"), "path"), badge="UNDER YOUR FEET", l1="HIDDEN", l2="WORLD?!")),
}

def make_cover(out, name, spec):
    W, H = c.W, c.H
    src, kind = spec["img"]
    path = src if kind == "path" else f2(src)
    img = Image.open(path).convert("RGB")
    s = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    x = (img.width - W) // 2; img = img.crop((x, 0, x + W, H))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(5, 12, 24, int(max(0, (y - H * 0.35) / (H * 0.65)) * 200)))
    img = Image.alpha_composite(img.convert("RGBA"), ov); d = ImageDraw.Draw(img)
    big = ImageFont.truetype(c.FONT, 190); mid = ImageFont.truetype(c.FONT, 64)
    def txt(t, y, f, fill, st):
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill, stroke_width=st, stroke_fill=(0, 0, 0))
    bw = d.textlength(spec["badge"], font=mid) + 80
    d.rounded_rectangle(((W - bw) / 2, 1050, (W + bw) / 2, 1140), 40, fill=(255, 183, 77))
    txt(spec["badge"], 1048, mid, (20, 20, 20), 0)
    for t, y, col in ((spec["l1"], 1160, (255, 255, 255)), (spec["l2"], 1350, (255, 183, 77))):
        sz = 190
        while ImageFont.truetype(c.FONT, sz).getlength(t) > 960: sz -= 6
        txt(t, y + (190 - sz) // 2, ImageFont.truetype(c.FONT, sz), col, 12)
    img.convert("RGB").save(os.path.join(out, name + "_cover.jpg"), quality=92)

if __name__ == "__main__":
  for key in (sys.argv[1:] or JOBS):
      ep, sub, lines, spec = JOBS[key]
      c.OUT = os.path.join(ep, sub); os.makedirs(c.OUT, exist_ok=True)
      c.LINES = lines
      c.cover = lambda o=c.OUT, s=spec, n=sub: make_cover(o, n, s)
      c.main()
      base = os.path.join(c.OUT, "ep01_short")
      os.replace(base + ".mp4", os.path.join(c.OUT, sub + ".mp4"))
      os.replace(base + ".en.srt", os.path.join(c.OUT, sub + ".en.srt"))
      for f in glob.glob(os.path.join(c.OUT, "[sv]?.*")) + [os.path.join(c.OUT, n) for n in ("concat.txt", "video_nocap.mp4")]:
          if os.path.exists(f): os.remove(f)
