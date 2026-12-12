"""Parthasarathy parts: map Flow downloads (NN_hash_2K.jpg) to the prompt file names and remove the Flow sparkle.
usage: .venv\Scripts\python tools\pt_clean.py <slug> [NN=hashprefix ...]   (extra args pick a file when two share NN)"""
import cv2, glob, os, re, sys, numpy as np
slug = sys.argv[1]
pick = dict(a.split("=") for a in sys.argv[2:])
D = os.path.join(r"D:\Claude Project\Perumal", slug)
src_dir = [p for p in glob.glob(D + "/*") if os.path.basename(p).lower() == "flow"][0]
OUT = os.path.join(D, "flow_clean"); os.makedirs(OUT, exist_ok=True)
ns = {}; exec(open(r"C:\Users\Radhika\AppData\Local\Temp\claude\C--Users-Radhika\0e45b673-8179-4369-bf65-9f1cd25f37f2\scratchpad\gen.py", encoding="utf8").read().split("BASE = r")[0], ns)
rows = ns["P1"] if slug.endswith("1") else ns["P2"]
files = {}
for f in sorted(glob.glob(src_dir + "/*.jpg")):
    n = int(os.path.basename(f).split("_")[0]); files.setdefault(n, []).append(f)
for n, (fn, _, _) in enumerate(rows, 1):
    c = files.get(n, [])
    if len(c) > 1 and str(n) in pick: c = [x for x in c if pick[str(n)] in x]
    if len(c) != 1: print("PROBLEM", n, c); continue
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
    cv2.imwrite(os.path.join(OUT, os.path.splitext(fn)[0] + ".jpg"), np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
print("done", len(os.listdir(OUT)))
