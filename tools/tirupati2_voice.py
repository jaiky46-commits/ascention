r"""Tirumala Tirupati, MYSTERY TELLING v1 (output/Ascention/tirupati-2-version) -- narration audio ONLY (no video, no render).

    .venv\Scripts\python tools\tirupati2_voice.py          (synthesise, ledger, narration.wav/mp3, QA, 60 s sample)
    .venv\Scripts\python tools\tirupati2_voice.py --ab     (also: A/B pronunciation samples in voice/pron_ab)

Voice = exactly the approved Tirupati video (tools/tirupati_build.py + briefs/tirupati.json): ta-IN-PallaviNeural, -6%, +0Hz,
style from config_doc.json tts ("storyteller"), cue pads 0.25 s / 1.0 s at a chapter change / 2.5 s after the last cue.
VOICE_FX is the brief's render-time chain: cues and narration.wav stay DRY (render.py applies the fx when it mixes), only
sample_opening_60s.mp3 has the fx so it sounds like the finished video.  Script text -> TTS text: square-bracket tags (layer
labels + sound tags) are stripped, then PRON (apply=True rows only).  Suspense pauses are NOT baked: they are ledger metadata.
Cache: work/tirupati2 only (work/tirupati and work/chakrapani are approved recordings and are never opened for writing).
Re-running resumes: cached cues, pads and cue mp3s are reused, nothing finished is re-recorded.
"""
import csv
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
os.environ["PATH"] = FF + os.pathsep + os.environ.get("PATH", "")

from pipeline import ledger, tts  # noqa: E402

PROJ = os.path.join(ROOT, "output", "Ascention", "tirupati-2-version")
VOICE_DIR = os.path.join(PROJ, "voice")
WORK = "work/tirupati2"
VOICE, RATE, PITCH = "ta-IN-PallaviNeural", "-6%", "+0Hz"          # = tools/tirupati_build.py (approved Tirupati video)
VOICE_FX = "bass=g=1.5:f=160,aecho=0.8:0.5:35:0.08"                 # = briefs/tirupati.json voice_fx (render-time)
STYLE = json.load(open("config_doc.json", encoding="utf-8"))["tts"].get("style")
N_CUES = 112
INTRO_AFTER, INTRO_S = "m28", 5.2                                    # channel intro pinned after m28; +5.2 s for later cues
SOUND_TAGS = ("SUSPENSE-RISE", "STING", "DROP", "RESOLVE")

# ------------------------------------------------------------------ pronunciation map (TTS text only)
# (script form, spoken respelling, apply?, why).  apply=False rows are only A/B-sampled (--ab) for the native check.
PRON = [
    ("கி.பி. ", "கிறிஸ்து பிறப்புக்குப் பிறகு ", True,
     "mechanical: the abbreviation dots make storyteller split it into its own sentence; the approved Tirupati tp62 read "
     "'கி . பி' then a 1.6 s hole before the year. Same respelling as the approved Chakrapani voice (ck_voice.py)"),
    ("ஜருகண்டி", "ஜரு கண்டி", False, "Telugu jarugandi; does Pallavi voice the க as g? sample only"),
    ("ஹாத்திராம்", "ஹாதிராம்", False, "Hathiram (Hindi hathi); geminate த்தி vs single தி, sample only"),
    ("பிருகு", "ப்ருகு", False, "Bhrigu; Tamil form பிருகு vs cluster ப்ரு, sample only"),
    ("தாள்ளபாக்கத்து", "தாளப்பாக்கத்து", False, "Tallapaka; common Tamil spelling is தாளப்பாக்கம், sample only"),
    ("திருமாமணி", "திரு மாமணி", False, "Tirumamani Mandapam; long compound, sample only"),
    ("வேங்கடாசல மகாத்மியம்", "வேங்கடாசல மஹாத்மியம்", False, "Venkatachala Mahatmya; க vs ஹ, sample only"),
]


def tts_text(text):
    for src, dst, apply, _ in PRON:
        if apply:
            text = text.replace(src, dst)
    return text


def parse_script():
    """Cues from the '## Narration' section only (### chapter heads, **mNN** lines); English from the cue sheet table."""
    lines = open(os.path.join(PROJ, "NARRATION.md"), encoding="utf-8").read().splitlines()
    a = next(i for i, ln in enumerate(lines) if ln.startswith("## Narration"))
    b = next(i for i, ln in enumerate(lines) if ln.startswith("## Cue sheet"))
    cues, chap = [], None
    for ln in lines[a + 1:b]:
        if ln.startswith("### "):
            chap = ln[4:].strip()
            continue
        m = re.match(r"^\*\*(m\d+)\*\*\s+(.*)$", ln.strip())
        if not m:
            continue
        raw = m.group(2).strip()
        tags = re.findall(r"\[([^\]]+)\]", raw)
        text = re.sub(r"\s+", " ", re.sub(r"\[[^\]]+\]", " ", raw)).strip()
        cues.append({"id": m.group(1), "chapter": chap, "text": text,
                     "sound_tags": [t for t in tags if t in SOUND_TAGS], "layer": [t for t in tags if t not in SOUND_TAGS]})
    en = {}
    for ln in lines[b:]:
        p = [x.strip() for x in ln.split("|")]
        if len(p) > 6 and re.fullmatch(r"m\d+", p[1]):
            en[p[1]] = p[5]
    for c in cues:
        c["en"] = en.get(c["id"], "")
    assert [c["id"] for c in cues] == [f"m{i:02d}" for i in range(N_CUES)], [c["id"] for c in cues][:5]
    for c in cues:   # nothing non-Tamil may reach the voice
        assert not re.search(r"[A-Za-z0-9\[\]*]", c["text"]), (c["id"], c["text"])
    return cues


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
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
    L = ledger.Ledger(f"{WORK}/tts_index.json")
    rows, pad_dir = [], f"{WORK}/pad"
    os.makedirs(pad_dir, exist_ok=True)
    t = 0.0
    for i, c in enumerate(cues):
        spoken = tts_text(c["text"])
        r = tts.synth_cue(c["id"], spoken, VOICE, RATE, PITCH, f"{WORK}/tts", L, STYLE)
        pad = 2.5 if i == N - 1 else (1.0 if cues[i + 1]["chapter"] != c["chapter"] else 0.25)   # Tirupati render recipe
        wav = f"{pad_dir}/{c['id']}.{os.path.basename(r['path']).split('.')[1]}.pad{int(pad * 1000)}.wav"
        if not os.path.exists(wav):
            run(["ffmpeg", "-y", "-v", "error", "-i", r["path"], "-af", f"aresample=24000,aformat=channel_layouts=mono,apad=pad_dur={pad}",
                 "-c:a", "pcm_s16le", wav])
        dur = probe(wav)
        cm = f"{VOICE_DIR}/cues/{c['id']}.mp3"
        if not os.path.exists(cm) or abs(probe(cm) - dur) > 0.1:
            run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-b:a", "96k", cm])
        w0 = r["words"][0]["offset_s"] if r["words"] else 0.0
        w1 = r["words"][-1]["offset_s"] + r["words"][-1]["duration_s"] if r["words"] else r["duration_s"]
        prev = cues[i - 1]["sound_tags"] if i else []
        rows.append({"id": c["id"], "chapter": c["chapter"], "start_s": round(t, 3), "end_s": round(t + dur, 3), "duration_s": round(dur, 3),
                     "speech_start_s": round(t + w0, 3), "speech_end_s": round(t + w1, 3), "gap_after_s": pad,
                     "tag": "+".join(c["sound_tags"]), "layer": "+".join(c["layer"]),
                     "pause_after": 0.6 if "DROP" in c["sound_tags"] else 0.0,          # metadata only, NOT baked
                     "pause_before": 0.3 if "STING" in prev else 0.0,                   # metadata only, NOT baked
                     "words": len(c["text"].split()), "tts_words": len([w for w in r["words"] if w["text"].strip(".,?!")]),
                     "text": c["text"], "tts_text": spoken, "en": c["en"], "wav": wav,
                     "word_timings": [{**w, "offset_s": round(w["offset_s"] + t, 3)} for w in r["words"]]})
        t += dur
        if i % 10 == 0:
            print("cue", i, "/", N, f"t={t:.1f}s", flush=True)
    total = t
    off = next(r["end_s"] for r in rows if r["id"] == INTRO_AFTER)
    for r in rows:
        r["real_start_s"] = round(r["start_s"] + (INTRO_S if r["start_s"] >= off - 1e-6 else 0.0), 3)

    slim = [{k: v for k, v in r.items() if k != "wav"} for r in rows]
    meta = {"voice": VOICE, "rate": RATE, "pitch": PITCH, "style": STYLE, "voice_fx_at_render": VOICE_FX, "cue_audio": "dry",
            "total_s": round(total, 3), "intro_after": INTRO_AFTER, "intro_s": INTRO_S, "real_total_s": round(total + INTRO_S, 3),
            "notes": "start/end = content clock (narration.wav). real_start_s adds the channel intro after m28. pause_after (0.6 s "
                     "after DROP) and pause_before (0.3 s on the cue after a STING) are for the sound stage; they are NOT in the audio. "
                     "gap_after_s is the silence that IS in the audio (plus the TTS's own 0.25 s cue tail).",
            "pron_applied": [{"from": s, "to": d, "why": w} for s, d, a, w in PRON if a], "cues": slim}
    json.dump(meta, open(f"{VOICE_DIR}/timing_ledger.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(f"{VOICE_DIR}/timing_ledger.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        cols = ["id", "chapter", "start_s", "end_s", "duration_s", "real_start_s", "speech_start_s", "speech_end_s", "gap_after_s",
                "tag", "pause_after", "pause_before", "layer", "words", "text", "en"]
        w.writerow(cols)
        for r in rows:
            w.writerow([r[k] for k in cols])

    lst = f"{WORK}/concat.txt"
    open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(r['wav']).replace(os.sep, '/')}'\n" for r in rows))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{VOICE_DIR}/narration.wav"])
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{VOICE_DIR}/narration.wav", "-b:a", "128k", f"{VOICE_DIR}/narration.mp3"])
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{VOICE_DIR}/narration.wav", "-t", "60", "-af", f"{VOICE_FX},afade=t=out:st=58:d=2",
         "-b:a", "128k", f"{VOICE_DIR}/sample_opening_60s.mp3"])
    print(f"narration {total:.1f}s = {total / 60:.2f} min", flush=True)
    qa(rows, total)
    if "--ab" in sys.argv:
        ab(cues)


def qa(rows, total):
    import statistics
    rep = {"voice": [VOICE, RATE, PITCH, STYLE], "total_s": round(total, 2), "total_min": round(total / 60, 2),
           "real_total_with_intro_s": round(total + INTRO_S, 2), "cues": len(rows)}
    rep["wav_vs_ledger_s"] = [round(probe(f"{VOICE_DIR}/narration.wav"), 2), round(total, 2)]
    e = run(["ffmpeg", "-nostats", "-i", f"{VOICE_DIR}/narration.wav", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    for key, pat in (("integrated_LUFS", r"I:\s+(-?[\d.]+) LUFS"), ("LRA", r"LRA:\s+([\d.]+) LU"), ("true_peak_dBFS", r"Peak:\s+(-?[\d.]+) dBFS")):
        m = re.findall(pat, e)
        rep[key] = float(m[-1]) if m else None
    s = run(["ffmpeg", "-nostats", "-i", f"{VOICE_DIR}/narration.wav", "-af", "silencedetect=noise=-45dB:d=1.4", "-f", "null", "-"]).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", s)]
    en = [float(x) for x, _ in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", s)]
    gaps = []
    for a, b in zip(st, en):
        cue = next((r["id"] for r in rows if r["start_s"] <= a < r["end_s"]), "?")
        gaps.append({"at_s": round(a, 2), "len_s": round(b - a, 2), "cue": cue})
    rep["silence_gaps_ge_1.4s"] = gaps
    # inner pauses: longest gap between consecutive words inside each cue
    inner = []
    for r in rows:
        ws = [w for w in r["word_timings"] if w["text"].strip(".,?!")]
        g = [(ws[k + 1]["offset_s"] - ws[k]["offset_s"] - ws[k]["duration_s"], ws[k]["text"]) for k in range(len(ws) - 1)]
        if g:
            mx = max(g)
            if mx[0] > 1.2:
                inner.append((r["id"], round(mx[0], 2), "after " + mx[1]))
    rep["inner_word_gaps_over_1.2s"] = inner
    rates = [(r["words"] / max(0.1, r["speech_end_s"] - r["speech_start_s"]), r) for r in rows]
    med = statistics.median(x for x, _ in rates)
    rep["median_words_per_s"] = round(med, 3)
    rep["words_per_min_overall"] = round(sum(r["words"] for r in rows) / (total / 60), 1)
    rep["script_words"] = sum(r["words"] for r in rows)
    rep["fast_cues(>1.35x median)"] = [(r["id"], round(x, 2)) for x, r in rates if x > 1.35 * med and r["words"] >= 4]
    rep["slow_cues(<0.65x median)"] = [(r["id"], round(x, 2)) for x, r in rates if x < 0.65 * med and r["words"] >= 4]
    rep["word_count_mismatch(script vs tts words)"] = [(r["id"], r["words"], r["tts_words"]) for r in rows if r["words"] != r["tts_words"]]
    rep["no_word_timings"] = [r["id"] for r in rows if not r["word_timings"]]
    rep["very_short_cues(<1.5s)"] = [(r["id"], r["duration_s"]) for r in rows if r["duration_s"] < 1.5]
    m67 = next(r for r in rows if r["id"] == "m67")
    rep["m67_door_opened"] = {"duration_s": m67["duration_s"], "speech_s": round(m67["speech_end_s"] - m67["speech_start_s"], 2),
                              "lead_silence_s": round(m67["speech_start_s"] - m67["start_s"], 2),
                              "silence_after_speech_s": round(m67["end_s"] - m67["speech_end_s"], 2)}
    rep["longest_cues"] = [(r["id"], r["duration_s"]) for r in sorted(rows, key=lambda r: -r["duration_s"])[:6]]
    rep["cues_over_40s"] = [r["id"] for r in rows if r["duration_s"] > 40]
    clip = []
    for r in rows:
        v = run(["ffmpeg", "-nostats", "-i", r["wav"], "-af", "volumedetect", "-f", "null", "-"]).stderr
        mx = re.search(r"max_volume: (-?[\d.]+) dB", v)
        if mx and float(mx.group(1)) > -0.5:
            clip.append((r["id"], float(mx.group(1))))
    rep["clipped_cues(peak>-0.5dB)"] = clip
    rep["tagged_cues"] = [(r["id"], r["tag"], r["pause_after"], r["pause_before"]) for r in rows if r["tag"] or r["pause_before"]]
    ch = {}
    for r in rows:
        d = ch.setdefault(r["chapter"], [r["start_s"], r["end_s"], r["real_start_s"]])
        d[1] = r["end_s"]
    fmt = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"  # noqa: E731
    rep["chapters"] = [{"title": k, "content_start": fmt(a), "real_start": fmt(rs), "content_start_s": round(a, 1),
                        "real_start_s": round(rs, 1), "min": round((b - a) / 60, 2)} for k, (a, b, rs) in ch.items()]
    rep["intro_at_s"] = next(r["end_s"] for r in rows if r["id"] == INTRO_AFTER)
    json.dump(rep, open(f"{VOICE_DIR}/qa_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))


def ab(cues):
    """Native-check samples: word alone (script / respelt) and the whole real cue (script / respelt), plus one compare file."""
    import asyncio
    import edge_tts
    d = f"{VOICE_DIR}/pron_ab"
    os.makedirs(d, exist_ok=True)
    Lab = ledger.Ledger(f"{WORK}/ab_index.json")
    seq = []
    for k, (src, dst, apply, why) in enumerate(PRON):
        cue = next(c for c in cues if src.strip() in c["text"])
        variants = [("a_script", src.strip(), tts_text(cue["text"]) if not apply else cue["text"]),
                    ("b_respell", dst.strip(), tts_text(cue["text"]) if apply else tts_text(cue["text"]).replace(src, dst))]
        for tag, word, line in variants:
            for kind, txt in (("word", word), ("cue", line)):
                out = f"{d}/{k:02d}_{tag}_{kind}.mp3"
                if not os.path.exists(out):
                    if kind == "word":
                        asyncio.run(edge_tts.Communicate(txt, VOICE, rate=RATE, pitch=PITCH).save(out))
                    else:
                        r = tts.synth_cue(f"ab{k:02d}{tag[0]}", txt, VOICE, RATE, PITCH, f"{WORK}/ab", Lab, STYLE)
                        run(["ffmpeg", "-y", "-v", "error", "-i", r["path"], "-b:a", "96k", out])
                seq.append((f"Word {k + 1}, version {tag[0].upper()}, {kind}.", out))
    # compare file: English label (en-IN) before each sample
    parts = []
    for n, (label, path) in enumerate(seq):
        lp = f"{WORK}/ab/label_{n:02d}.mp3"
        if not os.path.exists(lp):
            asyncio.run(edge_tts.Communicate(label, "en-IN-NeerjaNeural").save(lp))
        for p in (lp, path):
            w = f"{WORK}/ab/cmp_{len(parts):03d}.wav"
            run(["ffmpeg", "-y", "-v", "error", "-i", p, "-af", "aresample=24000,aformat=channel_layouts=mono,apad=pad_dur=0.6",
                 "-c:a", "pcm_s16le", w])
            parts.append(w)
    lst = f"{WORK}/ab/cmp.txt"
    open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(p).replace(os.sep, '/')}'\n" for p in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-b:a", "128k", f"{d}/00_compare_all.mp3"])
    json.dump([{"n": k + 1, "script": s, "respell": t, "applied": a, "why": w, "cue": next(c["id"] for c in cues if s.strip() in c["text"])}
               for k, (s, t, a, w) in enumerate(PRON)], open(f"{d}/index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("A/B samples in", d)


if __name__ == "__main__":
    main()
