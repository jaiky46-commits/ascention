"""tirupati v3: new first minute (8 Flow stills for cues tp00-tp07 up to 66.33 s) + re-render of old slot 5 (so its dissolve-in
comes from the new last picture) + segments tp00-tp07.  Writes ONLY to work/tirupati/v3.  Old files untouched."""
import glob, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tirupati_build as B
from PIL import Image, ImageDraw
from pipeline import visuals

V3 = f"{B.WORK}/v3"
os.makedirs(V3, exist_ok=True)
FD = f"{B.OUT}/Flow prompt"
FILES = []
for n in range(1, 9):
    hits = [f for f in os.listdir(FD) if f"tpf_{n:02d}_-_tp" in f and f.endswith(".jpg")]
    assert len(hits) == 1, (n, hits)
    FILES.append(f"{FD}/{hits[0]}")
assert len({B.sha1_file(f) for f in FILES}) == 8
FR = [240, 291, 239, 145, 239, 232, 410, 194]       # old part frame counts of slots 1-4 (= cue starts to 66.33 s)
NOTE1 = "Artist's reconstruction - not a photograph"
NOTE2 = "Painted depiction, not the temple's actual idol"
cues = [c for c in B.S.cues() if not c.get("intro")]
parts_old = B.WORK + "/parts"

def chip(ci, two):
    png = B.chip_overlay(cues[ci].get("tag"), NOTE1)
    if not two:
        return png
    out = f"{V3}/chip_two_{ci}.png"
    im = Image.open(png).convert("RGBA"); d = ImageDraw.Draw(im)
    f = visuals._latin(B.CONFIG, int(B.H * 0.022))
    bb = d.textbbox((0, 0), NOTE2, font=f)
    x, px, py = int(B.W * 0.03), 14, 8
    y = int(B.H * 0.045) + (int(B.H * 0.026) + 18 + 14 + 12 if cues[ci].get("tag") else 0) + (bb[3] + 2 * py) + 10
    d.rounded_rectangle([x, y, x + bb[2] + 2 * px, y + bb[3] + 2 * py], radius=8, fill=(0, 0, 0, 130), outline=(235, 225, 205, 170), width=1)
    d.text((x + px, y + py - bb[1] // 2), NOTE2, font=f, fill=(245, 235, 215, 255))
    im.save(out)
    return out

prev = None
for i in range(8):
    art = f"{B.OUT}/art/tpf_{i+1:02d}.jpg"
    Image.open(FILES[i]).convert("RGB").crop(B.CROP["default"]).save(art, quality=95)
    canvas = f"{V3}/s{i+1}.canvas.png"
    visuals.make_image_canvas(art, canvas, B.CONFIG, bias_y=0.35, darken=0.0)
    motion = "zoom_in" if i % 2 == 0 else "zoom_out"
    out = f"{V3}/n{i+1}_tp{i:02d}.mp4"
    print("slot", i + 1, motion, FR[i], flush=True)
    prev = B.render_still_slot(canvas, motion, FR[i], [(FR[i], chip(i, i == 7), out)], prev)

# old slot 5 re-rendered identically but dissolving in from the new last picture
n5 = sum(B.nb_frames(p) for p in sorted(glob.glob(parts_old + "/s05_*.mp4")))
pa = [(B.nb_frames(f"{parts_old}/s05_tp{k:02d}.mp4"), None, None) for k in (7, 8, 9)]
canvas5 = f"{B.WORK}/slots/s05.canvas.png"
parts5 = []
for k, (n, _, _) in zip((7, 8, 9), pa):
    old_png = None
    parts5.append((n, old_png, f"{V3}/r5_tp{k:02d}.mp4"))
# the overlay of old slot 5 = same chip as the original build (painting chip for the cue's tag)
for idx, k in enumerate((7, 8, 9)):
    tag = cues[k].get("tag")
    png = B.chip_overlay(tag, B.PAINT_NOTE) if (tag or B.PAINT_NOTE) else None
    parts5[idx] = (parts5[idx][0], png, parts5[idx][2])
print("slot 5 frames", n5, flush=True)
B.render_still_slot(canvas5, "zoom_out", n5, parts5, prev)

# piece tp07 = new tpf_08 part + r5_tp07
lst = f"{V3}/tp07.txt"
open(lst, "w").write(f"file '{os.path.abspath(V3)}/n8_tp07.mp4'\nfile '{os.path.abspath(V3)}/r5_tp07.mp4'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{V3}/piece_tp07.mp4"], check=True)
for i in range(8):
    src = f"{V3}/piece_tp07.mp4" if i == 7 else f"{V3}/n{i+1}_tp{i:02d}.mp4"
    want = 368 if i == 7 else FR[i]
    visuals.render_clip(src, f"{V3}/seg_tp{i:02d}.mp4", B.CONFIG, want, 0.0)
    print("seg", i, B.nb_frames(f"{V3}/seg_tp{i:02d}.mp4"), flush=True)
