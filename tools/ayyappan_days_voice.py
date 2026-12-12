# -*- coding: utf-8 -*-
r"""Kumar storyteller voice for the Ayyappan 41-day series.  .venv\Scripts\python tools\ayyappan_days_voice.py 1-3
Writes D:\Claude Project\Ayyappan\DAILY41\dayNN\voice\long.mp3 and short.mp3 (+ cue_times.json) using pipeline.tts (same as the renderer)."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline import tts, ledger
import ayyappan_days as ad

VOICE = "ta-LK-KumarNeural"
FX = "bass=g=2:f=120,aecho=0.8:0.6:40|75:0.14|0.07"


def make(n):
    d = ad.parse(n)
    base = os.path.join(ad.OUT, f"day{n:02d}", "voice")
    os.makedirs(base, exist_ok=True)
    led = ledger.Ledger(os.path.join(base, "tts_index.json"))
    for kind, items, col, rate in (("long", d["long"], 1, "-8%"), ("short", d["short"], 1, "-3%")):
        parts, times, t = [], [], 0.0
        for i, it in enumerate(items, 1):
            text = re.sub(r"\s*\[[^\]]*\]", "", it[col]).strip()
            r = tts.synth_cue(f"{kind}{i:02d}", text, VOICE, rate, "-4Hz", os.path.join(base, "cues"), led, style="storyteller")
            gap = 0.25
            parts.append((r["path"], gap)); times.append({"cue": i, "start": round(t, 2), "dur": round(r["duration_s"], 2)})
            t += r["duration_s"] + gap
        lst = os.path.join(base, f"{kind}.txt")
        sil = os.path.join(base, "gap.mp3")
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.25", "-q:a", "9", sil], check=True, capture_output=True)
        with open(lst, "w", encoding="utf-8") as f:
            for p, _ in parts:
                f.write(f"file '{os.path.abspath(p).replace(chr(92), '/')}'\nfile '{os.path.abspath(sil).replace(chr(92), '/')}'\n")
        out = os.path.join(base, f"{kind}.mp3")
        subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-af", FX, "-b:a", "96k", out], check=True, capture_output=True)
        json.dump(times, open(os.path.join(base, f"{kind}_cue_times.json"), "w"), indent=1)
        print(f"day {n:02d} {kind}: {len(items)} cues, {t / 60:.2f} min -> {out}", flush=True)


if __name__ == "__main__":
    a, _, b = sys.argv[1].partition("-")
    for n in range(int(a), int(b or a) + 1):
        make(n)
