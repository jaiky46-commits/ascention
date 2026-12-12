"""Jambavan Shorts renderer (1080x1920, 25 fps): Flow stills with sub-pixel (shake-free) eased zoom, Flow image-to-video clips, and a
synthesized 'eyes turn red' effect when that clip is missing.  Narration is muxed in one pass.
Usage: .venv\\Scripts\\python tools\\jv_render.py <slug>      -> output/Ascention/<slug>/<slug>.mp4
SPEC[slug] = [(start_cue, end_cue, kind, src, opts)]  kind: still | clip | eyes.   opts: crop=(x0,y0,x1,y1) in source px, dir=+1 zoom in / -1 out, z=max zoom, fx=(fx,fy) focus"""
import glob, json, os, subprocess, sys
import cv2
import numpy as np

W, H, FPS = 1080, 1920, 25
slug = sys.argv[1]
D = f"output/Ascention/{slug}"
os.environ["PATH"] = os.pathsep.join(glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))) + os.pathsep + os.environ["PATH"]

SPEC = {
    "jambavan-part1": [
        (0, 0, "still", "1_", {"dir": 1}), (1, 1, "still", "2_", {"dir": 1}), (2, 2, "still", "3_", {"dir": 1}),
        (3, 3, "clip", "Giant_bear", {}), (4, 4, "still", "05_", {"dir": 1}), (5, 5, "still", "06_", {"dir": 1}),
        (6, 6, "still", "7_", {"dir": 1}), (7, 7, "still", "8_", {"dir": 1}),
        (8, 8, "still", "05_", {"dir": 1, "crop": (700, 300, 1536, 1530), "z": 0.10}),       # Hanuman up close: "rise, Hanuman!"
        (9, 9, "eyes", "09_", {}), (10, 10, "clip", "Vanara_rises", {}),
        (11, 11, "still", "05_", {"dir": 1, "crop": (0, 200, 900, 1500), "z": 0.10}),         # Jambavan knowing look (cliffhanger; still 11 missing)
        (12, 12, "still", "1_", {"dir": -1, "crop": (0, 600, 1536, 2752)}),
        (13, 13, "still", "10_", {"dir": 1}),
    ],
    # time-based entries: ("t", start_s, end_s, kind, src, opts)
    "jambavan-part2": [
        ("t", 0, 8.0, "clip", "Hanuman_grows", {}), ("t", 8.0, 10.4, "still", "02_", {"dir": 1}), ("t", 10.4, 12.5, "still", "03_", {"dir": 1}),
        ("t", 12.5, 21.5, "still", "04_", {"dir": 1}), ("t", 21.5, 26.9, "still", "05_", {"dir": 1}), ("t", 26.9, 36.2, "still", "06_", {"dir": 1}),
        ("t", 36.2, 43.4, "still", "07_", {"dir": 1}), ("t", 43.4, 48.2, "still", "08_", {"dir": 1}),
        ("t", 48.2, 55.8, "still", "08_", {"dir": -1, "crop": (100, 1300, 1436, 2752), "z": 0.10}),
        ("t", 55.8, 65.7, "still", "09_", {"dir": 1}), ("t", 65.7, 70.3, "still", "03_", {"dir": -1, "crop": (0, 300, 1536, 2400), "z": 0.10}),
        ("t", 70.3, 76.1, "still", "01_", {"dir": 1}), ("t", 76.1, 87.4, "still", "10_", {"dir": 1}),
        ("t", 87.4, 94.7, "clip", "Blue_youth", {}), ("t", 94.7, 109.334, "still", "11_", {"dir": 1, "z": 0.10}),
    ],
}


def find(prefix, ext):
    hits = sorted(f for f in glob.glob(f"{D}/Flow/*.{ext}") if os.path.basename(f).startswith(prefix))
    assert len(hits) == 1, (prefix, hits)
    return hits[0]


def canvas(path, crop=None):
    im = cv2.imread(path)
    if crop:
        im = im[crop[1]:crop[3], crop[0]:crop[2]]
    h, w = im.shape[:2]
    s = max(W * 1.2 / w, H * 1.2 / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    return im


def warp(can, k_zoom, fx=0.5, fy=0.5):
    ch, cw = can.shape[:2]
    base = max(W / cw, H / ch) * 1.2 if False else None
    k = max(W / cw, H / ch) * 1.2 * 1.0 / 1.2 * k_zoom   # cover scale at zoom 1.0 (canvas is 1.2x the frame)
    cx, cy = cw * fx, ch * fy
    tx = W / 2 - k * cx
    ty = H / 2 - k * cy
    tx = min(0, max(W - k * cw, tx)); ty = min(0, max(H - k * ch, ty))
    return cv2.warpAffine(can, np.float32([[k, 0, tx], [0, k, ty]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def ease(t):
    return t * t * (3 - 2 * t)


def still_frames(path, n, o):
    can = canvas(path, o.get("crop"))
    z = o.get("z", 0.08)
    for i in range(n):
        t = ease(i / max(1, n - 1)) if o.get("dir", 1) > 0 else 1 - ease(i / max(1, n - 1))
        yield warp(can, 1.0 + z * t, *o.get("fx", (0.5, 0.5)))


def clip_frames(path, n, o):
    cap = cv2.VideoCapture(path)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 24
    for i in range(n):
        j = min(len(frames) - 1, int(i / FPS * src_fps))   # real time, first n/FPS seconds of the clip
        f = frames[j]
        f = f[0:1640, 79:1001]   # drops the bottom 280 px where Veo's 'Veo' text and the sparkle stamp sit; scaled back up below
        yield cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)


def eyes_frames(path, n, o):
    """still 09 pushing toward the eyes while both eyes ignite from amber to glowing red (synthetic stand-in for the missing Flow clip)."""
    img = cv2.imread(path); ih, iw = img.shape[:2]
    can = canvas(path)
    s = max(W * 1.2 / iw, H * 1.2 / ih)
    eyes = [(1100, 1290, 190), (250, 1340, 110)]    # source px: x, y, radius (big right eye, small left eye)
    yy, xx = np.mgrid[0:ih, 0:iw].astype(np.float32)
    mask = np.zeros((ih, iw), np.float32)
    for ex, ey, r in eyes:
        mask = np.maximum(mask, np.exp(-(((xx - ex) / r) ** 2 + ((yy - ey) / (r * 0.62)) ** 2)))
    mask = cv2.GaussianBlur(mask, (0, 0), 6)
    glow = cv2.GaussianBlur(mask, (0, 0), 55)
    base = img.astype(np.float32)
    red = np.zeros_like(base); red[..., 2] = 255; red[..., 1] = 40
    for i in range(n):
        t = i / max(1, n - 1); a = ease(min(1, t / 0.8)); pulse = 1 + 0.12 * np.sin(t * 6 * np.pi) * a
        m = (mask * a)[..., None]
        out = base * (1 - 0.85 * m) + red * 0.85 * m * pulse                    # iris turns red
        out += np.dstack([glow * 0, glow * 25, glow * 190]) * a * 0.8             # red glow bleed (BGR)
        frame = np.clip(out, 0, 255).astype(np.uint8)
        c = cv2.resize(frame, (round(iw * s), round(ih * s)), interpolation=cv2.INTER_AREA)
        fx = 0.5 + (0.62 - 0.5) * ease(t); fy = 0.44 + (0.47 - 0.44) * ease(t)     # slow push toward the eyes
        yield warp(c, 1.0 + 0.55 * ease(t), fx, fy)


def main():
    L = json.load(open(f"{D}/voice/timing_ledger.json", encoding="utf-8"))["cues"]
    out = f"{D}/{slug}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", f"{D}/voice/narration.mp3", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", out], stdin=subprocess.PIPE)
    prev = None
    for e in SPEC[slug]:
        if e[0] == "t":
            _, a, b, kind, src, o = e
            n = round(b * FPS) - round(a * FPS)
        else:
            a, b, kind, src, o = e
            n = round(L[b]["end_s"] * FPS) - round(L[a]["start_s"] * FPS)
        path = find(src, "mp4" if kind == "clip" else "jpg")
        gen = {"still": still_frames, "clip": clip_frames, "eyes": eyes_frames}[kind](path, n, o)
        for i, f in enumerate(gen):
            if prev is not None and i < 8:                      # short dissolve between shots
                al = (i + 1) / 9
                f = cv2.addWeighted(f, al, prev, 1 - al, 0)
            p.stdin.write(f.tobytes()); last = f
        prev = last
        print(a, b, kind, n, "frames", flush=True)
    p.stdin.close(); p.wait()
    print("DONE", out)


main()
