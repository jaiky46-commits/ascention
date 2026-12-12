r"""Measure the edit style of any mp4 against the Thirukkadaiyur reference budget (plan flickering-hatching-grove).
    .venv\Scripts\python tools\shot_audit.py video.mp4
Prints shots/min, per-minute cuts, distinct pictures, longest shot, hard-cut share, bed-vs-speech level."""
import glob, os, re, subprocess, sys
import numpy as np
from PIL import Image
FF = glob.glob(os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))
os.environ["PATH"] = os.pathsep.join(FF) + os.pathsep + os.environ["PATH"]
REF = {"shots_per_min": 16, "distinct_per_min": 13, "longest_s": 8, "bed_under_speech_db": (17, 20)}

def run(a): return subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="ignore")

def cuts(v, thr=0.12):
    r = run(["ffmpeg", "-i", v, "-vf", f"scale=320:-2,select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"])
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]

def dur(v): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v]).stdout)

def hashes(v, times):
    out = []
    for t in times:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", "crop=iw:ih*0.78:0:ih*0.06,scale=16:9,format=gray", "-f", "rawvideo", "-"], capture_output=True)
        if len(r.stdout) == 144:
            a = np.frombuffer(r.stdout, np.uint8).astype(float); out.append(a > a.mean())
    return out

def levels(v):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.float32); w = 4000
    n = len(a) // w; rms = np.sqrt((a[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-9
    db = 20 * np.log10(rms); return np.percentile(db, 95), np.percentile(db, 20)

if __name__ == "__main__":
    v = sys.argv[1]; D = dur(v); c = [0.0] + cuts(v) + [D]
    shots = [(a, b) for a, b in zip(c, c[1:]) if b - a >= 1.2]
    # merge: a "shot" shorter than 1.2 s is a flash/dissolve artefact
    mins = int(D // 60) + 1; per = [sum(1 for a, b in shots if int(a // 60) == m) for m in range(mins)]
    hs = hashes(v, [(a + b) / 2 for a, b in shots]); uniq = []
    for h in hs:
        if not any((h != u).sum() <= 10 for u in uniq): uniq.append(h)
    sp, bed = levels(v)
    L = max(b - a for a, b in shots)
    print(f"{v}\n length {D/60:.1f} min")
    print(f" shots {len(shots)} = {len(shots)/(D/60):.1f}/min   (ref {REF['shots_per_min']}/min)")
    print(f" shots per minute: {per}")
    print(f" distinct pictures ~{len(uniq)} = {len(uniq)/(D/60):.1f}/min   (ref {REF['distinct_per_min']}/min)")
    print(f" mean shot {np.mean([b-a for a,b in shots]):.1f}s, longest {L:.1f}s (limit {REF['longest_s']}s)")
    print(f" speech p95 {sp:.1f} dB, quiet p20 {bed:.1f} dB -> bed ~{sp-bed:.0f} dB under speech (ref {REF['bed_under_speech_db'][0]}-{REF['bed_under_speech_db'][1]})")
