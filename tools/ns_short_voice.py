r"""Nageswaraswamy/Thiruparankundram Shorts voice: OmniVoice MALE clone, per-line speed (slow lines 0.88). Resumable.

    .venv\Scripts\python tools\tk_short_voice.py            all 4
    .venv\Scripts\python tools\tk_short_voice.py 2 3        only those
Writes NARRATION.md (output\Ascention\thirukkadaiyur-short-N), en_short.json, raw wavs D:\...\thirukkadaiyur\short-N\voice\raw\cNNN.wav,
then pm_voice_omni.py (trim/pads/-22.4 LUFS/word timings) -> output\Ascention\thirukkadaiyur-short-N\voice, mirrored to D:\...\short-N\voice.
"""
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.stdout.reconfigure(encoding="utf-8")
from ns_shorts_data import SHORTS  # noqa: E402

PROJ = r"D:\Claude Project\Ascension\new-shorts-2026-11-06"
VT = r"D:\Claude Project\VoiceTest"
VPY = os.path.join(VT, "voice", "venv", "Scripts", "python.exe")
MVPY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
GEN = os.path.join(VT, "gen_ns_shorts.py")
SLOW = 0.88

GEN_SRC = r'''# written by tools/tk_short_voice.py -- OmniVoice MALE clone, same settings as gen_p1s45.py but per-line speed
import json, os, sys
import numpy as np, soundfile as sf, torch
from omnivoice import OmniVoice
jobs = json.load(open(sys.argv[1], encoding="utf8"))      # [{"wav", "text", "seed", "speed"}]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "male")
ref_text = open(os.path.join(here, "ref.txt"), encoding="utf8").read().strip()
dev = "cuda" if torch.cuda.is_available() else "cpu"
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=torch.float16 if dev == "cuda" else torch.float32)
prompt = model.create_voice_clone_prompt(ref_audio=os.path.join(here, "ref.wav"), ref_text=ref_text)
for j in jobs:
    if os.path.exists(j["wav"]):
        continue
    torch.manual_seed(j["seed"]); np.random.seed(j["seed"])
    audio = model.generate(text=j["text"], language="ta", voice_clone_prompt=prompt, speed=j["speed"], num_step=int(os.environ.get("NUM_STEP", "16")))[0]
    os.makedirs(os.path.dirname(j["wav"]), exist_ok=True)
    sf.write(j["wav"] + ".tmp.wav", audio, 24000)
    os.replace(j["wav"] + ".tmp.wav", j["wav"])
    print(os.path.basename(j["wav"]), f"{len(audio) / 24000:.1f} s", flush=True)
'''


def spoken(t):
    t = t.replace("\u201c", "").replace("\u201d", "").replace('"', "").strip()
    assert not re.search(r"[0-9A-Za-z]", t), f"latin letters or digits in a spoken line: {t}"
    return t


def main():
    ids = [int(a) for a in sys.argv[1:] if a.isdigit()] or sorted(SHORTS)
    for n in ids:
        s = SHORTS[n]
        lines = [spoken(t) for t, _, _ in s["lines"]]
        mv = os.path.join(ROOT, "output", "Ascention", f"{SHORTS[n]["slug"]}")
        os.makedirs(mv, exist_ok=True)
        open(os.path.join(mv, "NARRATION.md"), "w", encoding="utf-8").write(f"# {n}: {s['cover']}\n\n" + "\n".join(lines) + "\n")
        os.makedirs(os.path.join(PROJ, f"short-{n}"), exist_ok=True)
        json.dump([e for _, e, _ in s["lines"]], open(os.path.join(PROJ, f"short-{n}", "en_short.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        words = sum(len(x.split()) for x in lines)
        print(f"Short {n}: {len(lines)} lines, {words} words, {sum(1 for _, _, sl in s['lines'] if sl)} slow")
    if "--dry" in sys.argv:
        return
    open(GEN, "w", encoding="utf-8").write(GEN_SRC)
    for n in ids:
        s = SHORTS[n]
        slug = SHORTS[n]["slug"]
        raw = os.path.join(PROJ, f"short-{n}", "voice", "raw")
        os.makedirs(raw, exist_ok=True)
        jobs = [{"wav": os.path.join(raw, f"c{i:03d}.wav"), "text": spoken(t), "seed": 100 + i, "speed": SLOW if sl else 1.0}
                for i, (t, _, sl) in enumerate(s["lines"], 1)]
        for attempt in (1, 2):
            todo = [j for j in jobs if not os.path.exists(j["wav"])]
            if not todo:
                break
            jf = os.path.join(raw, "_jobs.json")
            json.dump(jobs, open(jf, "w", encoding="utf-8"), ensure_ascii=False)
            print(f"Short {n}: synthesising {len(todo)} line(s), pass {attempt}", flush=True)
            r = subprocess.run([VPY, GEN, jf], cwd=VT)
            print(f"  rc={r.returncode}", flush=True)
        missing = [j["wav"] for j in jobs if not os.path.exists(j["wav"])]
        if missing:
            print(f"STOP Short {n}: {len(missing)} line(s) failed: {missing}")
            sys.exit(1)
        led = os.path.join(ROOT, "output", "Ascention", slug, "voice", "timing_ledger.json")
        newest = max(os.path.getmtime(j["wav"]) for j in jobs)
        if not os.path.exists(led) or os.path.getmtime(led) < newest:
            r = subprocess.run([MVPY, os.path.join(ROOT, "tools", "pm_voice_omni.py"), slug, raw, "omnivoice-male"], cwd=ROOT)
            if r.returncode:
                print(f"STOP Short {n}: pm_voice_omni failed")
                sys.exit(1)
        d_voice = os.path.join(PROJ, f"short-{n}", "voice")
        src = os.path.join(ROOT, "output", "Ascention", slug, "voice")
        for f in ("timing_ledger.json", "timing_ledger.csv", "narration.wav", "narration.mp3", "qa_report.json"):
            if os.path.exists(os.path.join(src, f)):
                shutil.copy2(os.path.join(src, f), os.path.join(d_voice, f))
        total = json.load(open(led, encoding="utf-8"))["total_s"]
        print(f"Short {n}: narration {total:.1f} s" + ("   WARNING over 70 s" if total > 70 else "   ok"), flush=True)
    print("TK SHORT VOICES DONE")


if __name__ == "__main__":
    main()
