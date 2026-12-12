r"""Sabarimala stories Shorts: Kumar storyteller narration (config_doc.json tts), word-timed ledger, QA.

    .venv\Scripts\python tools\sabari_stories_short_voice.py a      -> D:\Claude Project\Ayyappan\sabarimala-stories-a-short-1\voice\
    .venv\Scripts\python tools\sabari_stories_short_voice.py b

Reads <proj>\NARRATION.md (one cue per line, "## " = chapter). Cached per cue (work/<slug>/tts_index.json), so re-runs resume.
Same recipe as tools/pm2v3_short_voice.py.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding="utf-8")
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")
from pipeline import ledger, tts  # noqa: E402

X = sys.argv[1].lower()
assert X in ("a", "b")
SLUG = f"sabarimala-stories-{X}-short-1"
PROJ = os.path.join(r"D:\Claude Project\Ayyappan", SLUG)
VOICE_DIR = os.path.join(PROJ, "voice")
WORK = "work/" + SLUG
CFG = json.load(open("config_doc.json", encoding="utf-8"))["tts"]
VOICE, RATE, PITCH, STYLE = CFG["voice"], CFG["rate"], CFG["pitch"], CFG.get("style")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(" ".join(cmd[:5]) + "\n" + r.stderr[-1500:])
    return r


def probe(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout.strip().split("\n")[0])


def parse():
    cues, chap = [], None
    for ln in open(os.path.join(PROJ, "NARRATION.md"), encoding="utf-8").read().splitlines():
        if ln.startswith("# "):
            continue
        if ln.startswith("## "):
            chap = ln[3:].strip()
            continue
        t = ln.strip()
        if t:
            assert not re.search(r"[0-9A-Za-z]", t), f"latin/digits in spoken line: {t}"
            cues.append({"id": f"c{len(cues):03d}", "text": t, "chapter": chap})
    return cues


def main():
    os.makedirs(f"{VOICE_DIR}/cues", exist_ok=True)
    os.makedirs(f"{WORK}/pad", exist_ok=True)
    cues = parse()
    N = len(cues)
    L = ledger.Ledger(f"{WORK}/tts_index.json")
    rows, t = [], 0.0
    for i, c in enumerate(cues):
        r = tts.synth_cue(c["id"], c["text"], VOICE, RATE, PITCH, f"{WORK}/tts", L, STYLE)
        pad = 0.9 if i == N - 1 else 0.3
        wav = f"{WORK}/pad/{c['id']}.{os.path.basename(r['path'])[5:-4]}.pad{int(pad * 1000)}.wav"
        if not os.path.exists(wav):
            run(["ffmpeg", "-y", "-v", "error", "-i", r["path"], "-af", f"aresample=24000,aformat=channel_layouts=mono,apad=pad_dur={pad}",
                 "-c:a", "pcm_s16le", wav])
        dur = probe(wav)
        ws = r["words"]
        w0 = ws[0]["offset_s"] if ws else 0.0
        w1 = ws[-1]["offset_s"] + ws[-1]["duration_s"] if ws else r["duration_s"]
        rows.append({"id": c["id"], "chapter": c["chapter"], "start_s": round(t, 3), "end_s": round(t + dur, 3), "duration_s": round(dur, 3),
                     "speech_start_s": round(t + w0, 3), "speech_end_s": round(t + w1, 3), "pad_after_s": pad,
                     "words": len(c["text"].split()), "tts_words": len(ws), "text": c["text"], "tts_text": c["text"], "wav": wav,
                     "word_timings": [{**w, "offset_s": round(w["offset_s"] + t, 3)} for w in ws]})
        t += dur
        print(f"  {c['id']} {dur:5.1f}s  {len(ws)}/{len(c['text'].split())} words", flush=True)
    slim = [{k: v for k, v in r.items() if k != "wav"} for r in rows]
    json.dump({"voice": VOICE, "rate": RATE, "pitch": PITCH, "style": STYLE, "total_s": round(t, 3), "cues": slim},
              open(f"{VOICE_DIR}/timing_ledger.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    lst = f"{WORK}/concat.txt"
    open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(r['wav']).replace(os.sep, '/')}'\n" for r in rows))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{VOICE_DIR}/narration.wav"])
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{VOICE_DIR}/narration.wav", "-b:a", "128k", f"{VOICE_DIR}/narration.mp3"])
    e = run(["ffmpeg", "-nostats", "-i", f"{VOICE_DIR}/narration.wav", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
    s = run(["ffmpeg", "-nostats", "-i", f"{VOICE_DIR}/narration.wav", "-af", "silencedetect=noise=-45dB:d=1.2", "-f", "null", "-"]).stderr
    rep = {"total_s": round(t, 2), "cues": N, "words": sum(r["words"] for r in rows), "LUFS": float(lufs[-1]) if lufs else None,
           "wav_s": round(probe(f"{VOICE_DIR}/narration.wav"), 2),
           "gaps_ge_1.2s": re.findall(r"silence_start: ([\d.]+)", s),
           "word_mismatch": [(r["id"], r["words"], r["tts_words"]) for r in rows if r["words"] != r["tts_words"]]}
    json.dump(rep, open(f"{VOICE_DIR}/qa_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False))


if __name__ == "__main__":
    main()
