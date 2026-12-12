r"""Kumbakonam 5 Divya Desams: the 3 Shorts' voice (OmniVoice female clone, same settings as D:\Claude Project\VoiceTest\gen_kb.py).

    .venv\Scripts\python tools\kdd_short_voice.py            all 3 Shorts
    .venv\Scripts\python tools\kdd_short_voice.py 2 3        only those Shorts
    .venv\Scripts\python tools\kdd_short_voice.py --dry      parse + print only, nothing synthesised

Steps per Short N (resumable; every finished file is skipped):
 1  parse SHORTS_v2.md -> the spoken Tamil line of every row; writes output\Ascention\kumbakonam-short-N\NARRATION.md (one line per cue,
    the format tools\pm_voice_omni.py expects for a '-short-' slug) and short-N\en_short.json (English subtitle per cue)
 2  wait until the long voice job is finished (kb.log has 'KB VOICE DONE' or no gen_kb.py process), then synthesise the missing
    lines with the voice venv: ref voice\female\ref.wav/ref.txt, language ta, speed 1.0, NUM_STEP 16, seed 100+cue,
    raw wavs -> D:\...\short-N\voice\raw\cNNN.wav (c001 = first line; naming is what pm_voice_omni wants).  A failed pass is retried once.
 3  tools\pm_voice_omni.py kumbakonam-short-N <raw dir> omnivoice-female  (trim, pads 0.25 s / 1.2 s at the end, -22.4 LUFS,
    word timings, timing_ledger.json) -> output\Ascention\kumbakonam-short-N\voice, mirrored to D:\...\short-N\voice
 4  total seconds per Short; WARNING if > 70 s (nothing is dropped; trim a line by hand).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.stdout.reconfigure(encoding="utf-8")
PROJ = r"D:\Claude Project\Perumal\kumbakonam-5-divya-desams"
VT = r"D:\Claude Project\VoiceTest"
VPY = os.path.join(VT, "voice", "venv", "Scripts", "python.exe")
MVPY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
GEN = os.path.join(VT, "gen_kdd_shorts.py")

GEN_SRC = r'''# written by tools/kdd_short_voice.py -- OmniVoice female clone, identical settings to gen_kb.py
import json, os, sys
import numpy as np, soundfile as sf, torch
from omnivoice import OmniVoice
jobs = json.load(open(sys.argv[1], encoding="utf8"))      # [{"wav": path, "text": str, "seed": int}]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "female")
ref_text = open(os.path.join(here, "ref.txt"), encoding="utf8").read().strip()
dev = "cuda" if torch.cuda.is_available() else "cpu"
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=torch.float16 if dev == "cuda" else torch.float32)
prompt = model.create_voice_clone_prompt(ref_audio=os.path.join(here, "ref.wav"), ref_text=ref_text)
for j in jobs:
    if os.path.exists(j["wav"]):
        continue
    torch.manual_seed(j["seed"]); np.random.seed(j["seed"])
    audio = model.generate(text=j["text"], language="ta", voice_clone_prompt=prompt, speed=1.0, num_step=int(os.environ.get("NUM_STEP", "16")))[0]
    os.makedirs(os.path.dirname(j["wav"]), exist_ok=True)
    sf.write(j["wav"] + ".tmp.wav", audio, 24000)
    os.replace(j["wav"] + ".tmp.wav", j["wav"])
    print(os.path.basename(j["wav"]), f"{len(audio) / 24000:.1f} s", flush=True)
'''


def spoken(t):
    t = t.replace("\u201c", "").replace("\u201d", "").replace('"', "").strip()
    assert not re.search(r"[0-9A-Za-z]", t), f"latin letters or digits in a spoken line (write numbers as Tamil words): {t}"
    return t


def parse_shorts():
    """{N: {"title", "cover", "cues": [{"n", "ta", "en", "pic"}]}} from SHORTS_v2.md."""
    out, cur = {}, None
    for ln in open(os.path.join(PROJ, "SHORTS_v2.md"), encoding="utf-8"):
        m = re.match(r"## SHORT (\d+): (.+?)\s{2,}\(", ln) or re.match(r"## SHORT (\d+): (.+)", ln)
        if m:
            cur = int(m.group(1))
            out[cur] = {"title": m.group(2).strip(), "cover": None, "cues": []}
            continue
        if cur is None:
            continue
        m = re.match(r"Cover text: \*\*(.+?)\*\*", ln)
        if m:
            out[cur]["cover"] = m.group(1).strip()
            continue
        if ln.startswith("| ") and not ln.startswith("| #") and not ln.startswith("|---"):
            c = [x.strip() for x in ln.strip().strip("|").split("|")]
            if len(c) >= 5 and re.fullmatch(r"\d+", c[0]):
                out[cur]["cues"].append({"n": int(c[0]), "ta": spoken(c[1]), "en": c[2], "pic": c[4]})
    assert sorted(out) == [1, 2, 3], sorted(out)
    for k, s in out.items():
        assert [c["n"] for c in s["cues"]] == list(range(1, len(s["cues"]) + 1)), (k, "cue numbering")
        assert s["cover"], f"Short {k}: no 'Cover text' line"
    return out


def long_voice_busy():
    log = os.path.join(VT, "kb.log")
    done = os.path.exists(log) and "KB VOICE DONE" in open(log, encoding="utf-8", errors="ignore").read()
    if done:
        return False
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'gen_kb\\.py|chain_kb' }).Count"],
                       capture_output=True, text=True)
    try:
        return int((r.stdout or "0").strip() or 0) > 0
    except ValueError:
        return True


def wait_idle():
    n = 0
    while long_voice_busy():
        if n % 10 == 0:
            print(time.strftime("%H:%M:%S"), "long-video voice still running; waiting...", flush=True)
        n += 1
        time.sleep(60)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ids = [int(a) for a in args] or [1, 2, 3]
    S = parse_shorts()
    for n in ids:
        s = S[n]
        slug = f"kumbakonam-short-{n}"
        mv = os.path.join(ROOT, "output", "Ascention", slug)
        os.makedirs(mv, exist_ok=True)
        lines = [c["ta"] for c in s["cues"]]
        open(os.path.join(mv, "NARRATION.md"), "w", encoding="utf-8").write(f"# {n}: {s['cover']}\n\n" + "\n".join(lines) + "\n")
        os.makedirs(os.path.join(PROJ, f"short-{n}"), exist_ok=True)
        json.dump([c["en"] for c in s["cues"]], open(os.path.join(PROJ, f"short-{n}", "en_short.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        words = sum(len(x.split()) for x in lines)
        print(f"Short {n}: {len(lines)} lines, {words} words (~{words / 2.4:.0f} s at 2.4 w/s)  cover: {s['cover']}")
    if "--dry" in sys.argv:
        print("dry run: NARRATION.md + en_short.json written, nothing synthesised")
        return

    wait_idle()
    open(GEN, "w", encoding="utf-8").write(GEN_SRC)
    for n in ids:
        s = S[n]
        slug = f"kumbakonam-short-{n}"
        raw = os.path.join(PROJ, f"short-{n}", "voice", "raw")
        os.makedirs(raw, exist_ok=True)
        jobs = [{"wav": os.path.join(raw, f"c{c['n']:03d}.wav"), "text": c["ta"], "seed": 100 + c["n"]} for c in s["cues"]]
        for attempt in (1, 2):
            todo = [j for j in jobs if not os.path.exists(j["wav"])]
            if not todo:
                break
            jf = os.path.join(raw, "_jobs.json")
            json.dump(jobs, open(jf, "w", encoding="utf-8"), ensure_ascii=False)
            print(f"Short {n}: synthesising {len(todo)} line(s), pass {attempt}", flush=True)
            r = subprocess.run([VPY, GEN, jf], cwd=VT)
            print(f"  rc={r.returncode}", flush=True)
            if attempt == 1 and r.returncode != 0:
                time.sleep(120)
                wait_idle()
        missing = [j["wav"] for j in jobs if not os.path.exists(j["wav"])]
        if missing:
            print(f"STOP Short {n}: {len(missing)} line(s) failed twice: {missing}")
            sys.exit(1)
        led = os.path.join(ROOT, "output", "Ascention", slug, "voice", "timing_ledger.json")
        newest_wav = max(os.path.getmtime(j["wav"]) for j in jobs)
        if not os.path.exists(led) or os.path.getmtime(led) < newest_wav:
            r = subprocess.run([MVPY, os.path.join(ROOT, "tools", "pm_voice_omni.py"), slug, raw, "omnivoice-female"], cwd=ROOT)
            if r.returncode:
                print(f"STOP Short {n}: pm_voice_omni failed")
                sys.exit(1)
        d_voice = os.path.join(PROJ, f"short-{n}", "voice")
        src = os.path.join(ROOT, "output", "Ascention", slug, "voice")
        for f in ("timing_ledger.json", "timing_ledger.csv", "narration.wav", "narration.mp3", "qa_report.json", "sample_opening_60s.mp3"):
            if os.path.exists(os.path.join(src, f)):
                shutil.copy2(os.path.join(src, f), os.path.join(d_voice, f))
        total = json.load(open(led, encoding="utf-8"))["total_s"]
        print(f"Short {n}: narration {total:.1f} s" + ("   WARNING: over 70 s, trim a line before rendering" if total > 70 else "   ok (<= 70 s)"), flush=True)
    print("SHORT VOICES DONE")


if __name__ == "__main__":
    main()
