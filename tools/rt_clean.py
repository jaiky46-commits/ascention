"""Ramanujar/Thirumayam Flow stills: rename Flow downloads to ps_NN.jpg (originals kept in flow/original/), remove the corner sparkle mark.
Usage: .venv\Scripts\python tools\rt_clean.py <slug> [--remap 14_b5e06563=11 18_77062292=20]
Same patch-copy + blend as tools/ps_clean.py, corner offset scaled to the image width (113 px at 1920... measured on 2752x1536 here)."""
import cv2, glob, os, re, shutil, sys
import numpy as np

slug = sys.argv[1]
remap = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
P = f"output/Ascention/{slug}/Flow"
O = f"{P}/original"
os.makedirs(O, exist_ok=True)
for f in sorted(glob.glob(P + "/*.jpg")):
    b = os.path.basename(f)
    key = re.match(r"(\d+_[0-9a-f]+)_2K", b).group(1)
    n = int(remap.get(key, key.split("_")[0]))
    shutil.move(f, f"{O}/ps_{n:02d}__{b}")
for f in sorted(glob.glob(O + "/ps_*__*.jpg")):
    n = re.match(r"ps_(\d\d)__", os.path.basename(f)).group(1)
    im = cv2.imread(f); h, w = im.shape[:2]
    s = w / 2752.0
    cx, cy, R = int(w - 113 * s), int(h - 113 * s), int(40 * s)
    q = int(27 * s)
    win = im[cy - R:cy + R, cx - R:cx + R].astype(np.float32).mean(2)
    sp = (win > np.median(win) + 18).astype(np.uint8) * 255
    sp = cv2.dilate(sp, np.ones((7, 7), np.uint8))
    box = np.zeros((2 * R, 2 * R), np.uint8); box[R - q:R + q, R - q:R + q] = 255
    m = cv2.bitwise_and(cv2.bitwise_or(sp, box), cv2.dilate(box, np.ones((13, 13), np.uint8)))
    ring = (cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0) & (m == 0)
    cur = im[cy - R:cy + R, cx - R:cx + R].astype(np.float32)
    best = None
    for dx, dy in [(-130, 0), (-100, -60), (0, -130), (-170, 0), (-60, -100), (-100, 60), (-200, -40), (0, -90)]:
        dx, dy = int(dx * s), int(dy * s)
        src = im[cy - R + dy:cy + R + dy, cx - R + dx:cx + R + dx].astype(np.float32)
        if src.shape != cur.shape:
            continue
        err = np.abs(src - cur)[ring].mean()
        if best is None or err < best[0]:
            best = (err, src)
    src = best[1]
    a = np.clip(cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 4)[..., None] * 1.6, 0, 1)
    src = src + (cur[ring].mean(0) - src[ring].mean(0))
    out = im.astype(np.float32)
    out[cy - R:cy + R, cx - R:cx + R] = cur * (1 - a) + src * a
    cv2.imwrite(f"{P}/ps_{n}.jpg", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
print(sorted(os.listdir(P)))
