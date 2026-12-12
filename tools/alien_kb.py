"""Smooth Ken Burns shots without jitter.

ffmpeg's zoompan rounds every frame's crop position to whole pixels, which makes slow moves shake, and a
min()/max() capped zoom stalls on long shots. Here every frame is warped from the still with a float
affine transform (cv2, cubic) driven by smoothstep-eased progress, then piped to x264.
    kb_render(still_path, out_mp4, n_frames, W, H, motion_index, fps=30)
"""
import subprocess, shutil
import cv2
import numpy as np

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"


def _ease(p):
    return p * p * (3 - 2 * p)


def kb_render(still, out, n, W, H, k, fps=30):
    img = cv2.imread(still, cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    dur = n / fps
    d = min(0.10 + 0.012 * dur, 0.26)                     # total zoom travel for the whole shot (slow, steady)
    mode = k % 5
    proc = subprocess.Popen([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                             "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                             "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    last = max(n - 1, 1)
    for i in range(n):
        e = _ease(i / last)
        if mode == 0:                                     # push in
            z, fx, fy = 1.0 + d * e, 0.5, 0.5
        elif mode == 2:                                   # pull out
            z, fx, fy = 1.0 + d * (1 - e), 0.5, 0.5
        elif mode == 1:                                   # pan left -> right
            z = 1.0 + d * 0.8; fx, fy = e, 0.5
        elif mode == 3:                                   # pan right -> left
            z = 1.0 + d * 0.8; fx, fy = 1 - e, 0.5
        else:                                             # push in while drifting up
            z = 1.0 + d * e; fx, fy = 0.5, 1 - 0.8 * e
        ww, wh = w / z, h / z                             # source window
        cx = ww / 2 + fx * (w - ww)                       # fx/fy = 0..1 across the free travel
        cy = wh / 2 + fy * (h - wh)
        x0, y0 = cx - ww / 2, cy - wh / 2
        sx, sy = W / ww, H / wh
        M = np.float64([[sx, 0, -x0 * sx], [0, sy, -y0 * sy]])
        frame = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError(f"ffmpeg failed for {out}")
