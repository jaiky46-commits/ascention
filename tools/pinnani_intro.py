r"""Pinnani 5-second channel intro: the logo image, animated, with the "detective noir" track.

    .\.venv\Scripts\python tools\pinnani_intro.py
Writes D:\Claude Project\Pinnani\brand\pinnani_intro.mp4 (1920x1080, 30 fps, AAC stereo 44.1 kHz) and
pinnani_intro_music.wav. Timeline (seconds): 0-0.6 image rises from dark, slow push-in the whole way;
1.5 the hit -- flash, bloom, light sweep across the emblem, tiny camera kick; lantern flickers throughout;
gold dust drifts up; 4.55-5.0 fade to black into the video.
"""
import os
import subprocess
import sys

os.environ["INTRO_DUR"] = "5.0"
os.environ["INTRO_HIT"] = "1.5"
os.environ["INTRO_NAME"] = "2.2"
sys.path.insert(0, os.path.dirname(__file__))

import cv2
import numpy as np

import pinnani_intro_music as pm

BRAND = r"D:\Claude Project\Pinnani\brand"
LOGO = os.path.join(BRAND, "logo_intro.jpg")
OUT = os.path.join(BRAND, "pinnani_intro.mp4")
MUSIC = os.path.join(BRAND, "pinnani_intro_music.wav")
W, H, FPS, DUR, HIT = 1920, 1080, 30, 5.0, 1.5
FRAMES = int(FPS * DUR)


def make_music():
    import wave
    s = pm.detective_noir()
    fade = np.clip((pm.DUR - pm.t) / 0.5, 0, 1) * np.clip(pm.t / 0.15, 0, 1)
    s = s * fade / (np.max(np.abs(s)) + 1e-9) * 0.9
    raw = MUSIC + ".dry.wav"
    with wave.open(raw, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(pm.SR)
        w.writeframes((s * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                    "aecho=0.8:0.7:60|130|210:0.35|0.22|0.12,lowpass=f=9000,loudnorm=I=-14:TP=-1.0,"
                    "atrim=0:5.0,afade=t=out:st=4.5:d=0.5",
                    "-ar", "44100", "-ac", "2", MUSIC], check=True)
    os.remove(raw)


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def build_layers():
    im = cv2.imread(LOGO)
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    sz = im.shape[0]
    # paint out the generator's star watermark (bottom right, outside the ring)
    im[int(sz * 0.93):, int(sz * 0.86):] = 0
    f = im.astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    cx = cy = sz / 2
    r = np.hypot(xx - cx, yy - cy) / (sz / 2)
    inside = (r < 0.97).astype(np.float32)
    # bloom source: only the bright parts (rings, letters, lamp flame, magnifier rim)
    lum = f.max(axis=2)
    bright = np.clip((lum - 0.55) / 0.45, 0, 1)[..., None] * f
    bloom = cv2.GaussianBlur(bright, (0, 0), sz * 0.012) + 0.7 * cv2.GaussianBlur(bright, (0, 0), sz * 0.035)
    # lantern region (flame) for flicker, in logo coordinates
    lamp = np.exp(-(((xx - sz * 0.80) / (sz * 0.07)) ** 2 + ((yy - sz * 0.245) / (sz * 0.06)) ** 2))[..., None]
    # light-sweep coordinate: diagonal axis through the emblem
    sweep_axis = (xx + yy * 0.6) / (sz * 1.6)
    return f, bloom, lamp.astype(np.float32), sweep_axis.astype(np.float32), inside, sz


def dust(rng, n=70):
    return [dict(x=rng.uniform(0, W), y=rng.uniform(0, H), vy=rng.uniform(14, 46), vx=rng.uniform(-8, 8),
                 r=rng.uniform(1.2, 3.6), a=rng.uniform(0.25, 0.8), ph=rng.uniform(0, 6.28)) for _ in range(n)]


def main():
    os.makedirs(BRAND, exist_ok=True)
    make_music()
    f, bloom, lamp, sweep_axis, inside, sz = build_layers()
    rng = np.random.default_rng(11)
    motes = dust(rng)
    base_scale = H * 0.97 / sz  # emblem nearly fills the frame height
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", MUSIC, "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-r", str(FPS), "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
           "-t", str(DUR), OUT]
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(FRAMES):
        t = i / FPS
        # slow push-in over the whole intro, plus a small kick at the hit
        z = 1.0 + 0.085 * smooth(t / DUR)
        kick = np.exp(-((t - HIT) / 0.09) ** 2) * 0.012 if t >= HIT - 0.02 else 0
        z += kick
        flick = 1 + 0.10 * np.sin(t * 17.0) * np.sin(t * 7.3 + 1) + 0.05 * np.sin(t * 41)
        # emblem image for this frame
        img = f.copy()
        img = img + lamp * (flick - 1) * 0.55 * f  # lantern flicker
        pulse = np.exp(-(t - HIT) / 0.35) if t >= HIT else 0.0
        bl = (0.20 + 0.85 * pulse) * (0.7 + 0.3 * smooth((t - 0.2) / 1.0))
        img = img + bloom * bl
        # light sweep from 1.5 to 2.9 s, across the emblem only
        if HIT <= t <= HIT + 1.5:
            p = (t - HIT) / 1.5
            band = np.exp(-(((sweep_axis - (-0.2 + 1.4 * p)) / 0.06) ** 2))[..., None]
            img = img + band * inside[..., None] * np.array([1.0, 0.82, 0.5], np.float32) * 0.42
        img = np.clip(img, 0, 1.4)
        # fade in / out
        fade_in = 0.30 + 0.70 * smooth(t / 0.6)
        fade_out = 1 - smooth((t - 4.55) / 0.45)
        img = img * fade_in * fade_out * (1 + 0.55 * pulse * 0.5)
        img = np.clip(img, 0, 1)
        # place on the 1920x1080 canvas with the zoom (affine, sub-pixel)
        s = base_scale * z
        M = np.float32([[s, 0, W / 2 - s * sz / 2], [0, s, H / 2 - s * sz / 2]])
        frame = cv2.warpAffine((img * 255).astype(np.uint8), M, (W, H), flags=cv2.INTER_LANCZOS4,
                               borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        # drifting gold dust on top
        layer = np.zeros((H, W, 3), np.float32)
        for m in motes:
            x = (m["x"] + m["vx"] * t) % W
            y = (m["y"] - m["vy"] * t) % H
            a = m["a"] * (0.6 + 0.4 * np.sin(t * 2.2 + m["ph"])) * fade_out
            cv2.circle(layer, (int(x), int(y)), max(1, int(round(m["r"]))), (a * 1.0, a * 0.78, a * 0.42), -1, cv2.LINE_AA)
        layer = cv2.GaussianBlur(layer, (0, 0), 1.6)
        frame = np.clip(frame.astype(np.float32) + layer * 255 * 0.9, 0, 255).astype(np.uint8)
        pipe.stdin.write(frame.tobytes())
    pipe.stdin.close()
    pipe.wait()
    print("wrote", OUT, FRAMES, "frames")


if __name__ == "__main__":
    main()
