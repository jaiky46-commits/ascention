"""Measure every narration line (median pitch F0, spectral centroid, loudness) and flag outliers.
    .venv\\Scripts\\python tools\\voice_check.py <episode_dir>
"""
import glob, os, subprocess, sys
import numpy as np

FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe")
SR = 16000


def load(p):
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def f0_median(x):
    fr, hop = 640, 320
    vals = []
    for i in range(0, len(x) - fr, hop):
        w = x[i:i + fr]
        if np.sqrt((w ** 2).mean()) < 0.02: continue
        w = w - w.mean()
        ac = np.correlate(w, w, "full")[fr - 1:]
        lo, hi = SR // 300, SR // 60
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] / (ac[0] + 1e-9) > 0.45: vals.append(SR / k)
    return float(np.median(vals)) if vals else 0.0


def centroid(x):
    sp = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return float((sp * f).sum() / (sp.sum() + 1e-9))


d = sys.argv[1]
rows = []
for p in sorted(glob.glob(os.path.join(d, "line???.mp3"))):
    x = load(p)
    if len(x) < SR: continue
    rows.append((os.path.basename(p), f0_median(x), centroid(x), float(np.sqrt((x ** 2).mean())), len(x) / SR))
f0 = np.array([r[1] for r in rows]); ce = np.array([r[2] for r in rows])
mf, sf = np.median(f0[f0 > 0]), np.std(f0[f0 > 0]); mc, sc = np.median(ce), np.std(ce)
print(f"median F0 {mf:.1f} Hz (sd {sf:.1f}) | median centroid {mc:.0f} Hz (sd {sc:.0f}) | {len(rows)} lines")
bad = []
for n, a, b, r, dd in rows:
    z1, z2 = (a - mf) / (sf + 1e-9), (b - mc) / (sc + 1e-9)
    flag = abs(z1) > 2 or abs(z2) > 2.2
    if flag: bad.append(n)
    print(f"{n} f0={a:6.1f} cen={b:6.0f} rms={r:.3f} dur={dd:5.1f} {'<-- OUTLIER' if flag else ''}")
print("outliers:", bad)
