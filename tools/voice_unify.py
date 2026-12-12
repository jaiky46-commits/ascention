"""Make every narration line sound like the same take: shift each line's pitch to the episode median
(rubberband, formants preserved, duration unchanged) and nudge outlier timbre with a gentle shelf EQ.
Timing is untouched, so beats.json / words.json / the rendered video stay valid. Only narration.mp3 is rebuilt.

    .venv\\Scripts\\python tools\\voice_unify.py <episode_dir> [skip_line_numbers_comma_separated]
"""
import glob, json, os, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe")
SR = 16000
MASTER = ("highpass=f=75,equalizer=f=130:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=2:g=1.5,"
          "acompressor=threshold=-18dB:ratio=3:attack=10:release=180:makeup=2")


def load(p):
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def f0_median(x):
    fr, hop, vals = 640, 320, []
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
    sp = np.abs(np.fft.rfft(x * np.hanning(len(x)))); f = np.fft.rfftfreq(len(x), 1 / SR)
    return float((sp * f).sum() / (sp.sum() + 1e-9))


d = sys.argv[1]
skip = {int(s) for s in sys.argv[2].split(",")} if len(sys.argv) > 2 and sys.argv[2] else set()
files = sorted(glob.glob(os.path.join(d, "line???.mp3")))
stats = {}
for p in files:
    x = load(p)
    stats[p] = (f0_median(x), centroid(x), len(x) / SR)
good = [(a, b) for a, b, dd in stats.values() if a > 0 and dd > 1.5]
T_F0 = float(np.median([a for a, _ in good])); T_C = float(np.median([b for _, b in good])); SD_C = float(np.std([b for _, b in good]))
print(f"target F0 {T_F0:.1f} Hz, centroid {T_C:.0f} Hz")
outd = os.path.join(d, "unified"); os.makedirs(outd, exist_ok=True)
for p in files:
    n = int(os.path.basename(p)[4:7]); a, b, dd = stats[p]
    q = os.path.join(outd, os.path.basename(p))
    filt = []
    if n not in skip and a > 0 and dd > 1.0:
        r = float(np.clip(T_F0 / a, 0.88, 1.12))
        if abs(r - 1) > 0.015: filt.append(f"rubberband=pitch={r:.4f}:formant=preserved:transients=smooth")
        z = (b - T_C) / (SD_C + 1e-9)
        if z > 1.3: filt.append(f"highshelf=f=3500:g={-min(4.0, 1.6 * (z - 1)):.1f}")
        elif z < -1.3: filt.append(f"highshelf=f=3000:g={min(4.0, 1.6 * (-z - 1)):.1f}")
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error", "-i", p]
    if filt: cmd += ["-af", ",".join(filt)]
    cmd += ["-b:a", "192k", q]
    subprocess.run(cmd, check=True)
    print(f"line{n:03d} f0 {a:6.1f} -> {'shift ' + str(round(r, 3)) if filt and 'rubberband' in filt[0] else 'keep'}  {'eq' if any('shelf' in f for f in filt) else ''}")

beats = json.load(open(os.path.join(d, "beats.json"))); S, total = beats["S"], beats["dur"]
inputs, fl, labels = [], "", []
for i, p in enumerate(sorted(glob.glob(os.path.join(outd, "line???.mp3")))):
    inputs += ["-i", p]
    ms = int(S[i] * 1000)
    fl += f"[{i}:a]aresample=24000,adelay={ms}|{ms}[d{i}];"; labels.append(f"[d{i}]")
fl += "".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0,{MASTER},apad,atrim=0:{total},loudnorm=I=-16:TP=-1.5:LRA=11[out]"
orig = os.path.join(d, "narration.mp3"); bak = os.path.join(d, "narration_original.mp3")
if not os.path.exists(bak) and os.path.exists(orig): os.replace(orig, bak)
subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", fl, "-map", "[out]", "-b:a", "192k", orig], check=True)
print("rebuilt", orig)
