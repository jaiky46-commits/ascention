"""Rajaraja temples-death Flow stills: remove the Flow corner sparkle mark IN PLACE in D:\\Claude Project\\Ascension\\rajaraja-temples-death\\Flow\\NN_*.jpg
(untouched originals are kept in ..\\flow_originals). Same patch-copy + blend as tools/rt_clean.py, corner offset scaled to image width (measured on 2752 px).
Usage: .venv\\Scripts\\python tools\\rr_clean.py [--test 1]   (--test N: write NN_*.clean_test.jpg next to the file instead of overwriting, for inspection)
"""
import glob, os, sys
import cv2
import numpy as np

P = r"D:\Claude Project\Ascension\rajaraja-temples-death\Flow"
test = sys.argv[sys.argv.index("--test") + 1] if "--test" in sys.argv else None


def clean(im):
    h, w = im.shape[:2]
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
    return np.clip(out, 0, 255).astype(np.uint8)


files = sorted(glob.glob(os.path.join(P, "[0-9][0-9]_*.jpg")))
files = [f for f in files if "clean_test" not in f]
if test:
    files = files[:int(test)]
n = 0
for f in files:
    im = cv2.imread(f)
    assert im is not None, f
    out = clean(im)
    if test:
        cv2.imwrite(f.replace(".jpg", ".clean_test.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 95])
    else:
        cv2.imwrite(f + ".tmp.jpg", out, [cv2.IMWRITE_JPEG_QUALITY, 95])
        os.replace(f + ".tmp.jpg", f)
    n += 1
print("cleaned", n, "images", "(test files written)" if test else "(in place)")
