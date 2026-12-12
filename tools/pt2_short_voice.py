r"""Parthasarathy Part 2 Shorts (usage: pt_short_voice.py <1|2>); copy of ps_voice.py -- narration audio ONLY (no video).

    .venv\Scripts\python tools\pp_voice.py            (synthesise, ledger, narration.wav/mp3, QA, 60 s sample)
    .venv\Scripts\python tools\pp_voice.py --ab       (also: A/B pronunciation samples for the native check)

Voice = the channel config (config_doc.json tts: Kumar storyteller, rate/pitch from config).  The TTS text is the
script text passed through PRON (below); subtitles/captions always use the ORIGINAL script text (the ledger keeps both).
Everything is cached (work/pathala-srinivasan/tts_index.json), so re-running resumes and re-records nothing finished.
Output: <project>/voice/{cues/cNNN.mp3, timing_ledger.json, timing_ledger.csv, narration.wav, narration.mp3,
        sample_opening_60s.mp3, qa_report.json, pron_ab/*}
"""
import csv
import json
import os
import re
import subprocess
import sys
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")

from pipeline import ledger, tts  # noqa: E402

SID = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "1"
SLUG = "parthasarathy-part2-short-" + SID.replace("parthasarathy-part2-short-", "")
PROJ = os.path.join(ROOT, "output", "Ascention", SLUG)
VOICE_DIR = os.path.join(PROJ, "voice")
WORK = "work/" + SLUG
CFG = json.load(open("config_doc.json", encoding="utf-8"))["tts"]
VOICE, RATE, PITCH, STYLE = CFG["voice"], CFG["rate"], CFG["pitch"], CFG.get("style")

# ------------------------------------------------------------------ pronunciation map (TTS text only)
# (script form, spoken respelling, apply?, why).  apply=False entries are only A/B-sampled for the native check
# (--ab): I cannot judge Tamil pronunciation by ear, so the voice's own default reading is kept unless the problem is
# mechanical (Latin script, abbreviation, digits, a full stop that would split the sentence).
PRON = [
]


def write_narration():
    """NARRATION.md for this Short from parthasarathy-part2/SHORTS.md (one cue per '- IMAGE ... | text' line)."""
    src = open(r"D:/Claude Project/Perumal/parthasarathy-part2/SHORTS.md", encoding="utf-8").read()
    sec = re.split(r"^## SHORT ", src, flags=re.M)[int(SLUG[-1])]
    lines = [m.group(1).strip() for m in (re.match(r"- IMAGE .*? \| (.*)$", l) for l in sec.splitlines()) if m]
    open(os.path.join(PROJ, "NARRATION.md"), "w", encoding="utf-8").write("# " + sec.splitlines()[0] + "\n\n" + "\n".join(lines) + "\n")


def tts_text(text):
    for src, dst, apply, _ in PRON:
        if apply:
            text = text.replace(src, dst)
    return text


def parse_script():
    write_narration()
    cues, chap, n = [], None, 0
    for ln in open(os.path.join(PROJ, "NARRATION.md"), encoding="utf-8").read().splitlines():
        if ln.startswith("# "):
            continue
        if ln.startswith("## "):
            chap = ln[3:].strip()
            continue
        t = ln.strip()
        if not t or t.startswith("v2:") or t.startswith("Spoken text only") or t.startswith("Part ") or t.startswith("Each `## `"):
            continue
        cues.append({"id": f"c{n:03d}", "text": t, "chapter": chap})
        n += 1
    return cues


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(" ".join(cmd[:5]) + "\n" + r.stderr[-1500:])
    return r


def probe(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout.strip().split("\n")[0])


def main():
    os.makedirs(f"{VOICE_DIR}/cues", exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    cues = parse_script()
    N = len(cues)
    pass
    L = ledger.Ledger(f"{WORK}/tts_index.json")
    rows, pad_dir = [], f"{WORK}/pad"
    os.makedirs(pad_dir, exist_ok=True)
    t = 0.0
    base = sum(tts.synth_cue(c["id"], tts_text(c["text"]), VOICE, RATE, PITCH, f"{WORK}/tts", L, STYLE)["duration_s"] for c in cues) + 0.25 * (N - 1) + 1.2
    extra = min(1.2, max(0.0, 60.6 - base) / max(1, N - 2))     # dramatic pauses between the middle lines so the Short reaches 60 s
    print("base total", round(base, 2), "extra pause per middle cue", round(extra, 2), flush=True)
    for i, c in enumerate(cues):
        spoken = tts_text(c["text"])
        r = tts.synth_cue(c["id"], spoken, VOICE, RATE, PITCH, f"{WORK}/tts", L, STYLE)
        pad = max(1.2, 60.6 - t - r["duration_s"]) if i == N - 1 else (1.0 if cues[i + 1]["chapter"] != c["chapter"] else 0.25 + (extra if 1 <= i <= N - 2 else 0.0))   # same as the Tirupati render recipe
        wav = f"{pad_dir}/{c['id']}.{os.path.basename(r['path'])[5:-4]}.pad{int(pad * 1000)}.wav"
        if not os.path.exists(wav):
            run(["ffmpeg", "-y", "-v", "error", "-i", r["path"], "-af", f"aresample=24000,aformat=channel_layouts=mono,apad=pad_dur={pad}",
                 "-c:a", "pcm_s16le", wav])
        cm = f"{VOICE_DIR}/cues/{c['id']}.mp3"
        if not os.path.exists(cm) or abs(probe(cm) - (r["duration_s"] + pad)) > 0.1:
            run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-b:a", "96k", cm])
        dur = probe(wav)
        w0 = r["words"][0]["offset_s"] if r["words"] else 0.0
        w1 = r["words"][-1]["offset_s"] + r["words"][-1]["duration_s"] if r["words"] else r["duration_s"]
        rows.append({"id": c["id"], "chapter": c["chapter"], "start_s": round(t, 3), "end_s": round(t + dur, 3), "duration_s": round(dur, 3),
                     "speech_start_s": round(t + w0, 3), "speech_end_s": round(t + w1, 3), "pad_after_s": pad,
                     "words": len(c["text"].split()), "tts_words": len(r["words"]), "text": c["text"], "tts_text": spoken, "wav": wav,
                     "word_timings": [{**w, "offset_s": round(w["offset_s"] + t, 3)} for w in r["words"]]})
        t += dur
        if i % 20 == 0:
            print("cue", i, "/", N, f"t={t:.1f}s", flush=True)
    total = t

    # ledger (JSON has word timings on the cumulative clock; CSV is the compact table)
    slim = [{k: v for k, v in r.items() if k != "wav"} for r in rows]
    json.dump({"voice": VOICE, "rate": RATE, "pitch": PITCH, "style": STYLE, "total_s": round(total, 3), "cues": slim},
              open(f"{VOICE_DIR}/timing_ledger.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(f"{VOICE_DIR}/timing_ledger.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cue_id", "chapter", "start_s", "end_s", "duration_s", "speech_start_s", "speech_end_s", "pad_after_s", "words"])
        for r in rows:
            w.writerow([r["id"], r["chapter"], r["start_s"], r["end_s"], r["duration_s"], r["speech_start_s"], r["speech_end_s"],
                        r["pad_after_s"], r["words"]])

    # concatenated narration
    lst = f"{WORK}/concat.txt"
    open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(r['wav']).replace(os.sep, '/')}'\n" for r in rows))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{VOICE_DIR}/narration.wav"])
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{VOICE_DIR}/narration.wav", "-b:a", "128k", f"{VOICE_DIR}/narration.mp3"])
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{VOICE_DIR}/narration.wav", "-t", "60", "-af", "afade=t=out:st=58:d=2", "-b:a", "128k",
         f"{VOICE_DIR}/sample_opening_60s.mp3"])
    print(f"narration {total:.1f}s = {total / 60:.2f} min", flush=True)

    qa(rows, total)
    if "--ab" in sys.argv:
        ab(cues)


def qa(rows, total):
    import statistics
    rep = {"total_s": round(total, 2), "total_min": round(total / 60, 2), "cues": len(rows)}
    rep["wav_vs_ledger_s"] = [round(probe(f"{VOICE_DIR}/narration.wav"), 2), round(total, 2)]
    # loudness / peak
    e = run(["ffmpeg", "-nostats", "-i", f"{VOICE_DIR}/narration.wav", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    for key, pat in (("integrated_LUFS", r"I:\s+(-?[\d.]+) LUFS"), ("LRA", r"LRA:\s+([\d.]+) LU"), ("true_peak_dBTP", r"Peak:\s+(-?[\d.]+) dBFS")):
        m = re.findall(pat, e)
        rep[key] = float(m[-1]) if m else None
    # silence gaps longer than 1.5 s inside the narration (outside intended chapter pads)
    s = run(["ffmpeg", "-nostats", "-i", f"{VOICE_DIR}/narration.wav", "-af", "silencedetect=noise=-45dB:d=1.4", "-f", "null", "-"]).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", s)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", s) and
          [m[0] for m in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", s)]]
    gaps = []
    for a, b in zip(st, en):
        cue = next((r["id"] for r in rows if r["start_s"] <= a < r["end_s"]), "?")
        gaps.append({"at_s": round(a, 2), "len_s": round(b - a, 2), "cue": cue})
    rep["silence_gaps_ge_1.4s"] = gaps
    # per-cue checks
    rates = [(r["words"] / max(0.1, r["speech_end_s"] - r["speech_start_s"]), r) for r in rows]
    med = statistics.median(x for x, _ in rates)
    rep["median_words_per_s"] = round(med, 2)
    rep["fast_cues(>1.35x median)"] = [(r["id"], round(x, 2)) for x, r in rates if x > 1.35 * med and r["words"] >= 4]
    rep["slow_cues(<0.65x median)"] = [(r["id"], round(x, 2)) for x, r in rates if x < 0.65 * med and r["words"] >= 4]
    rep["word_count_mismatch(script vs tts words)"] = [(r["id"], r["words"], r["tts_words"]) for r in rows if r["words"] != r["tts_words"]]
    rep["no_word_timings"] = [r["id"] for r in rows if r["tts_words"] == 0]
    rep["very_short_cues(<0.8s)"] = [r["id"] for r in rows if r["duration_s"] < 0.8]
    rep["longest_cues"] = [(r["id"], r["duration_s"]) for r in sorted(rows, key=lambda r: -r["duration_s"])[:6]]
    rep["cues_over_40s"] = [r["id"] for r in rows if r["duration_s"] > 40]
    # clipped cues: sample peak per cue
    clip = []
    for r in rows:
        v = run(["ffmpeg", "-nostats", "-i", r["wav"], "-af", "volumedetect", "-f", "null", "-"]).stderr
        mx = re.search(r"max_volume: (-?[\d.]+) dB", v)
        if mx and float(mx.group(1)) > -0.5:
            clip.append((r["id"], float(mx.group(1))))
    rep["clipped_cues(peak>-0.5dB)"] = clip
    # chapters
    ch = {}
    for r in rows:
        d = ch.setdefault(r["chapter"], [r["start_s"], r["end_s"]])
        d[1] = r["end_s"]
    rep["chapters"] = [{"title": k, "start": round(a, 1), "end": round(b, 1), "min": round((b - a) / 60, 2)} for k, (a, b) in ch.items()]
    json.dump(rep, open(f"{VOICE_DIR}/qa_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != "chapters"}, ensure_ascii=False, indent=1))


def ab(cues):
    """Native-check samples: each risky word alone and the real cue that contains it (as recorded)."""
    import asyncio
    import edge_tts
    d = f"{VOICE_DIR}/pron_ab"
    os.makedirs(d, exist_ok=True)
    for k, (src, dst, apply, why) in enumerate(PRON):
        if src == "Subscribe" or src.startswith("கி.பி"):
            continue
        for tag, w in (("a_script", src), ("b_respell", dst)):
            if tag == "b_respell" and dst == src:
                continue
            out = f"{d}/{k:02d}_{tag}.mp3"
            if not os.path.exists(out):
                asyncio.run(edge_tts.Communicate(w, VOICE, rate=RATE, pitch=PITCH).save(out))
    print("A/B samples in", d)


if __name__ == "__main__":
    main()
