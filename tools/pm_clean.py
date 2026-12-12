r"""Padmanabhaswamy: map Flow downloads (NN_hash_2K.jpg) to FLOW_PROMPTS names and remove the Flow sparkle (algorithm from tools/pt_clean.py).
usage: .venv\Scripts\python tools\pm_clean.py <part 1|2>"""
import cv2, glob, os, re, sys, numpy as np
part = sys.argv[1]
D = rf"D:\Claude Project\Perumal\padmanabhaswamy-part{part}"
src_dir = os.path.join(D, "FLow")
OUT = os.path.join(D, "flow_clean"); os.makedirs(OUT, exist_ok=True)
rows = re.findall(r"^\| (\d\d) \| `(pm\d_\d\d_[a-z0-9_]+)\.png`", open(os.path.join(D, "FLOW_PROMPTS.md"), encoding="utf8").read(), re.M)
names = {int(n): s for n, s in rows}
# files whose Flow download number differs from the real slot (checked by eye on a contact sheet)
OVERRIDE = {"12_32e08cd9": 6, "28_61d6dd75": 29}
files = {}
for f in sorted(glob.glob(src_dir + "/*.jpg")):
    b = os.path.basename(f); key = "_".join(b.split("_")[:2])
    n = OVERRIDE.get(key, int(b.split("_")[0])); files.setdefault(n, []).append(f)
for n, fn in names.items():
    c = files.get(n, [])
    if len(c) != 1: print("PROBLEM", n, fn, c); continue
    im = cv2.imread(c[0]); h, w = im.shape[:2]
    cx, cy = w - 113, h - 113; R = 40
    win = im[cy-R:cy+R, cx-R:cx+R].astype(np.float32).mean(2)
    sp = (win > np.median(win) + 18).astype(np.uint8) * 255
    sp = cv2.dilate(sp, np.ones((7, 7), np.uint8))
    box = np.zeros((2*R, 2*R), np.uint8); box[R-27:R+27, R-27:R+27] = 255
    m = cv2.bitwise_or(sp, box)
    m = cv2.bitwise_and(m, cv2.dilate(box, np.ones((13, 13), np.uint8)))
    ring = (cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0) & (m == 0)
    cur = im[cy-R:cy+R, cx-R:cx+R].astype(np.float32)
    best = None
    for dx, dy in [(-130, 0), (-100, -60), (0, -130), (-170, 0), (-60, -100), (-100, 60), (-200, -40), (0, -90)]:
        s = im[cy-R+dy:cy+R+dy, cx-R+dx:cx+R+dx].astype(np.float32)
        err = np.abs(s - cur)[ring].mean()
        if best is None or err < best[0]: best = (err, s)
    s = best[1]
    a = np.clip(cv2.GaussianBlur(m.astype(np.float32)/255, (0, 0), 4)[..., None] * 1.6, 0, 1)
    s = s + (cur[ring].mean(0) - s[ring].mean(0))
    out = im.copy().astype(np.float32)
    out[cy-R:cy+R, cx-R:cx+R] = cur*(1-a) + s*a
    cv2.imwrite(os.path.join(OUT, fn + ".jpg"), np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
print("cleaned", len(os.listdir(OUT)), "of", len(names))
