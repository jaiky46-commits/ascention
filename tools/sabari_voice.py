r"""Sabarimala 3 Routes: Short + 10-min long voice, OmniVoice FEMALE clone (user 2026-12-02), same settings as tools/kdd_short_voice.py.

    .venv\Scripts\python tools\sabari_voice.py            Short, then long (resumable; finished wavs are skipped)
    .venv\Scripts\python tools\sabari_voice.py short      Short only
    .venv\Scripts\python tools\sabari_voice.py --dry      parse + print only

Short: one cue per [Mxx] line  -> slug sabarimala-routes-short-1
Long : one cue per sentence     -> slug sabarimala-routes-long  (## பகுதி headings = chapters; channel-intro marker after L08 is kept in cue_map.json)
Raw wavs in D:\Claude Project\Ayyappan\sabarimala-routes\voice\<short|long>\raw\cNNN.wav, then tools\pm_voice_omni.py.
"""
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.stdout.reconfigure(encoding="utf-8")
PROJ = r"D:\Claude Project\Ayyappan\sabarimala-routes"
VT = r"D:\Claude Project\VoiceTest"
VPY = os.path.join(VT, "voice", "venv", "Scripts", "python.exe")
MVPY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
GEN = os.path.join(VT, "gen_kdd_shorts.py")   # same female-clone generator (written by kdd_short_voice.py)
TA = re.compile("[\u0B80-\u0BFF]")


def spoken(t):
    t = t.replace("\u201c", "").replace("\u201d", "").replace('"', "").strip()
    assert not re.search(r"[0-9A-Za-z]", t), f"latin/digits in spoken line: {t}"
    return t


def parse_short():
    txt = open(os.path.join(PROJ, "SHORT_NARRATION_ELEVENLABS.md"), encoding="utf-8").read().split("## English")[0]
    cues, tag = [], None
    for ln in txt.splitlines():
        m = re.match(r"\[(M\d+)", ln)
        if m:
            tag = m.group(1)
            continue
        if tag and TA.search(ln) and not ln.startswith("#"):
            cues.append({"tag": tag, "ta": spoken(ln)})
            tag = None
    assert len(cues) == 21, len(cues)
    return cues


def parse_long():
    txt = open(os.path.join(PROJ, "LONG_NARRATION_v2.md"), encoding="utf-8").read().split("## Fact notes")[0]
    cues, tag, chap = [], None, None
    for ln in txt.splitlines():
        s = ln.strip()
        if s.startswith("## "):
            chap = s[3:].strip()
            continue
        m = re.match(r"\[([LV]\d+b?)", s)
        if m:
            tag = m.group(1)
            continue
        if not s or s.startswith("[") or s.startswith("#") or not TA.search(s):
            continue
        for sen in re.findall(r"[^.!?]+[.!?]?", s):
            sen = sen.strip()
            if TA.search(sen):
                cues.append({"tag": tag, "chapter": chap, "ta": spoken(sen)})
    return cues


def write_narration(slug, cues, short):
    mv = os.path.join(ROOT, "output", "Ascention", slug)
    os.makedirs(mv, exist_ok=True)
    if short:
        body = "# Sabarimala 3 routes Short\n\n" + "\n".join(c["ta"] for c in cues) + "\n"
    else:
        out, chap = ["# Sabarimala 3 routes long"], None
        for i, c in enumerate(cues, 1):
            if c["chapter"] != chap:
                chap = c["chapter"]
                out.append(f"\n## {chap}")
            out.append(f"{i}. {c['ta']}")
        body = "\n".join(out) + "\n"
    p = os.path.join(mv, "NARRATION.md")
    open(p + ".new", "w", encoding="utf-8").write(body)
    os.replace(p + ".new", p)
    return mv


def voice(name, slug, cues, seed0):
    short = name == "short"
    write_narration(slug, cues, short)
    d = os.path.join(PROJ, "voice", name)
    raw = os.path.join(d, "raw")
    os.makedirs(raw, exist_ok=True)
    json.dump([{"n": i, **c} for i, c in enumerate(cues, 1)], open(os.path.join(d, "cue_map.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    words = sum(len(c["ta"].split()) for c in cues)
    print(f"{name}: {len(cues)} cues, {words} words", flush=True)
    if "--dry" in sys.argv:
        return
    jobs = [{"wav": os.path.join(raw, f"c{i:03d}.wav"), "text": c["ta"], "seed": seed0 + i} for i, c in enumerate(cues, 1)]
    for attempt in (1, 2):
        todo = [j for j in jobs if not os.path.exists(j["wav"])]
        if not todo:
            break
        jf = os.path.join(raw, "_jobs.json")
        json.dump(jobs, open(jf, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"{name}: synthesising {len(todo)} line(s), pass {attempt}", flush=True)
        r = subprocess.run([VPY, GEN, jf], cwd=VT)
        print(f"  rc={r.returncode}", flush=True)
    missing = [j["wav"] for j in jobs if not os.path.exists(j["wav"])]
    if missing:
        print(f"STOP {name}: {len(missing)} line(s) failed twice")
        sys.exit(1)
    r = subprocess.run([MVPY, os.path.join(ROOT, "tools", "pm_voice_omni.py"), slug, raw, "omnivoice-female"], cwd=ROOT)
    if r.returncode:
        print(f"STOP {name}: pm_voice_omni failed")
        sys.exit(1)
    src = os.path.join(ROOT, "output", "Ascention", slug, "voice")
    for f in ("timing_ledger.json", "timing_ledger.csv", "narration.wav", "narration.mp3", "qa_report.json", "sample_opening_60s.mp3"):
        if os.path.exists(os.path.join(src, f)):
            shutil.copy2(os.path.join(src, f), os.path.join(d, f))
    total = json.load(open(os.path.join(src, "timing_ledger.json"), encoding="utf-8"))["total_s"]
    print(f"{name.upper()} VOICE DONE: {total:.1f} s ({total / 60:.2f} min)", flush=True)


def main():
    assert os.path.exists(GEN), GEN
    which = [a for a in sys.argv[1:] if not a.startswith("--")] or ["short", "long"]
    if "short" in which:
        voice("short", "sabarimala-routes-short-1", parse_short(), 300)
    if "long" in which:
        voice("long", "sabarimala-routes-long", parse_long(), 500)
    print("SABARI VOICE ALL DONE")


if __name__ == "__main__":
    main()
