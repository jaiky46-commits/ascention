# -*- coding: utf-8 -*-
r"""Karthigai Deepam - Kumar storyteller narration (fast path). One mp3 per spoken line (pipeline.tts storyteller style), cached; then
voice_pallavi/narration.wav + timing.json (the folder name is what ascension_render's Pallavi path reads).
    .venv\Scripts\python tools\kd_kumar_voice.py"""
import hashlib, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT); sys.path.insert(0, ROOT)
FFB = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FFB + os.pathsep + os.environ.get("PATH", "")
from pipeline import tts
A = os.path.join(r"D:\Claude Project\Ascension", sys.argv[1])
VOICE, RATE, PITCH, GAP = "ta-LK-KumarNeural", "-8%", "-4Hz", 0.45
raw = open(os.path.join(A, "NARRATION.md"), encoding="utf8").read().splitlines()
raw = raw[1:next((k for k,x in enumerate(raw) if x.startswith("## ")), len(raw))]
L = [l.strip().replace('"', "") for l in raw if l.strip() and not l.startswith("#")]
out = os.path.join(A, "voice_pallavi"); cues = os.path.join(out, "cues"); os.makedirs(cues, exist_ok=True)
items = []
for i, t in enumerate(L):
    p = os.path.join(cues, f"c{i:03d}_{hashlib.sha1((t + RATE + PITCH).encode()).hexdigest()[:8]}.mp3")
    if not os.path.exists(p):
        tts._synth_story(t, VOICE, RATE, PITCH, p + ".tmp.mp3"); os.replace(p + ".tmp.mp3", p)
    items.append((t, p)); print(i + 1, "/", len(L), flush=True)
sil = os.path.join(out, "gap.wav")
subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(GAP), sil], capture_output=True)
t0, led = 0.0, []
with open(os.path.join(out, "list.txt"), "w") as f:
    for t, p in items:
        d = tts._probe_duration(p); led.append({"text": t, "start": round(t0, 2), "dur": round(d, 2)}); t0 += d + GAP
        f.write(f"file '{p.replace(chr(92), '/')}'\nfile '{sil.replace(chr(92), '/')}'\n")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(out, "list.txt"), "-ar", "24000", "-ac", "1", os.path.join(out, "narration.wav")], capture_output=True, check=True)
json.dump(led, open(os.path.join(out, "timing.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(f"DONE {len(L)} lines, {t0:.0f}s ({t0/60:.1f} min)", flush=True)
