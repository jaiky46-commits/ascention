"""Rebuild voice_pallavi/narration.wav + timing.json from the cached cue mp3s with REAL gaps and sample-exact timing
(the first version's ffmpeg concat dropped the gaps, so timing.json ran ~3.7% longer than the audio)."""
import json, os, subprocess, sys, wave
import numpy as np
A = r"D:\Claude Project\Ascension"
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe")
SR = 24000
def dec(p):
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16)
for proj in sys.argv[1:]:
    out = os.path.join(A, proj, "voice_pallavi"); led = json.load(open(os.path.join(out, "timing.json"), encoding="utf8"))
    cues = sorted(f for f in os.listdir(os.path.join(out, "cues")) if f.endswith(".mp3"))
    assert len(cues) == len(led), (len(cues), len(led))
    raw = open(os.path.join(A, proj, "NARRATION.md"), encoding="utf8").read().splitlines()
    if "-short-" not in proj: raw = raw[next(k for k, l in enumerate(raw) if l.startswith("## ")):]
    chap, L = None, []
    for l in raw:
        l = l.strip()
        if l.startswith("## "): chap = l[3:]
        elif l and not l.startswith("#"): L.append(chap)
    parts, t, new, prev = [], 0.0, [], None
    for i, (f, m) in enumerate(zip(cues, led)):
        a = dec(os.path.join(out, "cues", f))
        gap = 0.0 if i == 0 else (0.75 if L[i] != prev else 0.45)
        parts.append(np.zeros(int(gap * SR), np.int16)); t += gap
        new.append({"text": m["text"], "start": round(t, 3), "dur": round(len(a) / SR, 3)})
        parts.append(a); t += len(a) / SR; prev = L[i]
    wav = np.concatenate(parts)
    with wave.open(os.path.join(out, "narration.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(wav.tobytes())
    json.dump(new, open(os.path.join(out, "timing.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(proj, len(new), "lines", round(len(wav) / SR, 1), "s")
