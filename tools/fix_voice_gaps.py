# -*- coding: utf-8 -*-
r"""Rebuild narration.wav WITH the 0.45 s gaps (the concat demuxer dropped gap.wav).
   python tools\fix_voice_gaps.py <episode-folder-name> [outdir]
Reads voice\list.txt (cue mp3 order) from D:\Claude Project\Ascension\<folder>, writes <outdir>\narration.wav + .mp3
(default outdir = C:\Users\Radhika\Ascension_render\<folder>\voice_fixed, because D: may be full)."""
import os, re, subprocess, sys, wave
name = sys.argv[1]
src = os.path.join(r"D:\Claude Project\Ascension", name, "voice")
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(r"C:\Users\Radhika\Ascension_render", name, "voice_fixed")
os.makedirs(out, exist_ok=True)
GAP = 0.45; SR = 24000
cues = [m.group(1) for m in re.finditer(r"file '([^']+cues/[^']+\.mp3)'", open(os.path.join(src, "list.txt"), encoding="utf8").read())]
sil = b"\x00\x00" * int(SR * GAP)
with wave.open(os.path.join(out, "narration.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    for i, c in enumerate(cues):
        pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", c, "-f", "s16le", "-ar", str(SR), "-ac", "1", "-"], capture_output=True, check=True).stdout
        w.writeframes(pcm)
        if i < len(cues) - 1: w.writeframes(sil)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(out, "narration.wav"), "-b:a", "128k", os.path.join(out, "narration.mp3")], check=True)
print("ok", name, len(cues), "cues ->", out)
